import json
import unittest
from pathlib import Path
from evaluate import evaluate
from prime_finance.nlu import parse

class EvaluationTests(unittest.TestCase):
    def test_decimal_comma_and_alias(self):
        result = parse("gastei 50,25 merc")
        self.assertEqual((result.name, result.amount, result.desc), ("expense", "50.25", "mercado"))

    def test_empty_and_unrelated_abstain(self):
        for text in ("", "   ", "qual a previsão do tempo"):
            self.assertIsNone(parse(text))

    def test_evaluator_does_not_hide_failures(self):
        rows = evaluate([{"id":"deliberate-mismatch", "category":"test",
                          "text":"recebi 500", "expected":None}])
        self.assertFalse(rows[0]["passed"])
        self.assertEqual(rows[0]["actual"]["name"], "income")

    def test_dataset_schema_and_unique_ids(self):
        cases = json.loads((Path(__file__).resolve().parents[1] / "examples/cases.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cases), len({case["id"] for case in cases}))
        self.assertTrue(all(set(case) == {"id","category","text","expected"} for case in cases))
        self.assertEqual({case["category"] for case in cases}, {"supported","abstention","challenge"})

if __name__ == "__main__":
    unittest.main()
