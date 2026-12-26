import json
import unittest
from pathlib import Path

from checker import check_grounding

ROOT = Path(__file__).resolve().parent.parent
REF_TEXT = (ROOT / "examples" / "refund_policy.txt").read_text(encoding="utf-8")
CASES = json.loads((ROOT / "examples" / "cases.json").read_text(encoding="utf-8"))


class TestGroundingChecker(unittest.TestCase):
    def test_example_cases(self):
        for case in CASES:
            with self.subTest(case=case["name"]):
                result = check_grounding(
                    REF_TEXT,
                    case["answer"],
                    required_facts=case.get("required_facts", []),
                )
                self.assertEqual(result["overall_verdict"], case["expected_overall"])
                self.assertEqual(
                    len(result["missing_required_facts"]),
                    case["expected_missing_count"],
                )

    def test_empty_answer_is_unsupported(self):
        result = check_grounding(REF_TEXT, "   ")
        self.assertEqual(result["overall_verdict"], "unsupported")
        self.assertEqual(result["claims"], [])


if __name__ == "__main__":
    unittest.main()
