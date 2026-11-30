"""Evaluate an unchanged rule-based baseline on synthetic Portuguese examples."""
import json
from dataclasses import asdict
from pathlib import Path
from prime_finance.nlu import parse

ROOT = Path(__file__).resolve().parent

def evaluate(cases):
    rows = []
    for case in cases:
        error = None
        try:
            intent = parse(case["text"])
            actual = {k: v for k, v in asdict(intent).items() if v is not None} if intent else None
        except Exception as exc:
            actual = None
            error = type(exc).__name__
        rows.append({**case, "actual": actual, "error": error,
                     "passed": error is None and actual == case["expected"]})
    return rows

def render(rows):
    passed = sum(row["passed"] for row in rows)
    lines = ["# Evaluation report", "",
             f"Exact-match cases: **{passed}/{len(rows)}**.", "",
             "Synthetic diagnostic set; not a representative benchmark or an estimate of real-world accuracy.",
             "Expected results were specified before execution. Null means abstain and request clarification.",
             "All non-null fields must match exactly; exceptions count as failures.", "",
             "| Group | Exact matches |", "|---|---|"]
    for group in sorted({row["category"] for row in rows}):
        subset = [row for row in rows if row["category"] == group]
        lines.append(f"| {group} | {sum(r['passed'] for r in subset)}/{len(subset)} |")
    lines += ["", "| Case | Text | Expected | Actual | Result |", "|---|---|---|---|---|"]
    def cell(value):
        return json.dumps(value, ensure_ascii=False).replace("|", "&#124;").replace("\n", " ")
    for row in rows:
        result = "PASS" if row["passed"] else "FAIL"
        lines.append(f"| {row['id']} | {cell(row['text'])} | {cell(row['expected'])} | {cell(row['actual'])} | {result} |")
    return "\n".join(lines) + "\n"

if __name__ == "__main__":
    cases = json.loads((ROOT / "examples/cases.json").read_text(encoding="utf-8"))
    rows = evaluate(cases)
    destination = ROOT / "docs/evaluation.md"
    destination.parent.mkdir(exist_ok=True)
    destination.write_text(render(rows), encoding="utf-8")
    print(f"Exact matches: {sum(row['passed'] for row in rows)}/{len(rows)}")
    print("Report: docs/evaluation.md")
