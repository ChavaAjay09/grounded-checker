import argparse
import json
import re
from pathlib import Path
from typing import Any

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "to", "of", "in", "on", "for", "with", "at", "by", "from", "as", "or",
    "and", "if", "then", "than", "that", "this", "these", "those", "it",
    "its", "you", "your", "we", "our", "they", "their", "can", "may", "will",
    "would", "should", "could", "must", "do", "does", "did", "have", "has",
    "had", "all", "any", "only", "up",
}

NEGATION_WORDS = {"no", "not", "never", "without", "none", "cannot", "can't", "don't", "doesn't", "won't"}


def normalize_tokens(text: str) -> set[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in STOPWORDS}


def extract_numbers(text: str) -> set[str]:
    return set(re.findall(r"\b\d+(?:\.\d+)?\b", text))


def has_negation(text: str) -> bool:
    words = set(re.findall(r"[a-z0-9']+", text.lower()))
    return bool(words & NEGATION_WORDS)


def split_claims(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def score_claim_against_sentences(claim: str, ref_sentences: list[str]) -> dict[str, Any]:
    claim_tokens = normalize_tokens(claim)
    claim_nums = extract_numbers(claim)
    claim_neg = has_negation(claim)

    if not claim_tokens:
        return {
            "claim": claim,
            "verdict": "unsupported",
            "overlap": 0.0,
            "evidence": "",
            "reason": "Claim contains no substantive terms to verify.",
        }

    best_sentence = ""
    best_overlap = 0.0

    for sent in ref_sentences:
        sent_tokens = normalize_tokens(sent)
        if not sent_tokens:
            continue
        overlap = len(claim_tokens & sent_tokens) / len(claim_tokens)
        if overlap > best_overlap:
            best_overlap = overlap
            best_sentence = sent

    ref_nums = extract_numbers(best_sentence)
    ref_neg = has_negation(best_sentence)

    if best_overlap >= 0.45:
        if claim_neg != ref_neg:
            return {
                "claim": claim,
                "verdict": "contradicts",
                "overlap": round(best_overlap, 2),
                "evidence": best_sentence,
                "reason": "Matches policy topic but flips negation.",
            }
        if claim_nums and ref_nums and not claim_nums.issubset(ref_nums):
            return {
                "claim": claim,
                "verdict": "contradicts",
                "overlap": round(best_overlap, 2),
                "evidence": best_sentence,
                "reason": f"Numeric mismatch: claim has {sorted(claim_nums)}, policy has {sorted(ref_nums)}.",
            }

    if best_overlap >= 0.65:
        verdict, reason = "supported", "Strong token alignment with reference sentence."
    elif best_overlap >= 0.35:
        verdict, reason = "partial", "Some terms match the policy, but extra unverified details are present."
    else:
        verdict, reason = "unsupported", "Insufficient overlap with any sentence in the reference document."

    return {
        "claim": claim,
        "verdict": verdict,
        "overlap": round(best_overlap, 2),
        "evidence": best_sentence,
        "reason": reason,
    }


def find_missing_facts(answer: str, required_facts: list[str] | None) -> list[str]:
    if not required_facts:
        return []
    answer_tokens = normalize_tokens(answer)
    missing = []
    for fact in required_facts:
        fact_tokens = normalize_tokens(fact)
        if not fact_tokens:
            continue
        coverage = len(fact_tokens & answer_tokens) / len(fact_tokens)
        if coverage < 0.6:
            missing.append(fact)
    return missing


def check_grounding(
    reference_text: str,
    answer_text: str,
    required_facts: list[str] | None = None,
) -> dict[str, Any]:
    ref_sentences = split_claims(reference_text)
    claims = split_claims(answer_text)
    results = [score_claim_against_sentences(c, ref_sentences) for c in claims]

    verdicts = {r["verdict"] for r in results}
    if not results or verdicts == {"unsupported"}:
        overall = "unsupported"
    elif "contradicts" in verdicts:
        overall = "contradicts"
    elif verdicts == {"supported"}:
        overall = "supported"
    else:
        overall = "partial"

    return {
        "overall_verdict": overall,
        "claims": results,
        "missing_required_facts": find_missing_facts(answer_text, required_facts),
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check which claims in an AI answer are grounded in a reference document."
    )
    parser.add_argument("--reference", required=True, help="Path to reference policy text file.")
    parser.add_argument("--answer", required=True, help="AI answer string to verify.")
    parser.add_argument("--require", action="append", default=[], help="Optional required fact (repeatable).")
    args = parser.parse_args()

    ref_text = Path(args.reference).read_text(encoding="utf-8")
    report = check_grounding(ref_text, args.answer, required_facts=args.require)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
