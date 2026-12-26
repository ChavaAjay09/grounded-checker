# Grounded or Not

A zero-dependency, deterministic Python CLI tool that checks whether claims in AI-generated answers are grounded in a reference policy document.

Given a reference document and an AI-generated answer, the tool splits the answer into sentence-level claims, compares each claim against the closest policy sentence, and returns a verdict along with evidence and any omitted required facts.

## ✨ Features

- **Zero External Dependencies:** Uses only Python's standard library (`argparse`, `json`, `re`, `pathlib`, and `typing`).
- **Per-Claim Verdicts:** Classifies claims into four categories:
  - `supported`
  - `partial`
  - `unsupported`
  - `contradicts`
- **Contradiction Detection:** Identifies negation flips (e.g., "not eligible" vs. "eligible") and numeric mismatches (e.g., 30 days vs. 90 days) on high-overlap topics.
- **Required-Fact Checking:** Optionally identifies important policy facts omitted from an answer using the `--require` argument.
- **Deterministic & Auditable:** Every verdict includes an overlap score, matched policy sentence (`evidence`), and a short explanation (`reason`).

## 📁 Project Structure

```text
grounded-checker/
├── checker.py               # CLI and grounding checker
├── examples/
│   ├── refund_policy.txt    # Sample reference policy
│   └── cases.json           # Four example test cases
├── tests/
│   └── test_checker.py      # Unit tests
└── README.md                # Project documentation
```

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- No external dependencies
- No `pip install` required

### 1. Clone the Repository

```bash
git clone https://github.com/ChavaAjay09/grounded-checker.git

cd grounded-checker
```

### 2. Run the Test Suite

Run the built-in test cases to verify the functionality:

```bash
python -m unittest discover -s tests -v
```

### 3. Run the CLI

Run the checker against a reference policy document and an AI-generated answer:

```bash
python checker.py \
  --reference examples/refund_policy.txt \
  --answer "Customers can request a refund within 30 days."
```

### 4. Check for Missing Required Facts

Use `--require` to identify policy facts that must be included in the answer:

```bash
python checker.py \
  --reference examples/refund_policy.txt \
  --answer "Customers can request a refund within 30 days." \
  --require "Refunds are processed within 7 business days."
```

## 📊 Verdict Categories

| Verdict | Description |
|---|---|
| `supported` | The claim is directly supported by the reference policy. |
| `partial` | The claim is only partially supported by the reference policy. |
| `unsupported` | No sufficient supporting evidence is found. |
| `contradicts` | The claim conflicts with information in the reference policy. |

## 🧪 Testing

The project includes a Python `unittest` suite covering:

- Supported claims
- Unsupported claims
- Partially supported claims
- Contradictory claims
- Empty-answer handling

Run all tests using:

```bash
python -m unittest discover -s tests -v
```

## 🎯 Project Goal

AI-generated answers can sound convincing even when they contain unsupported or incorrect information.

**Grounded or Not** aims to make AI responses more reliable by providing a lightweight, deterministic, and explainable way to verify claims against trusted reference documents.

---

**Built with Python 🐍 | Zero Dependencies | Open Source**
