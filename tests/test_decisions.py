import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/validate"))
import check
import decision
import research


class DecisionTests(unittest.TestCase):
    def setUp(self):
        self.cases = {row["id"]: row for row in check.read("research/decision-cases.json")}

    def test_same_amounts_different_document_results(self):
        for key, field, expected in [
            ("linked", "receipt-link", "matched"),
            ("reference-absent", "receipt-link", "missing"),
            ("wrong-currency", "receipt-currency", "mismatch"),
            ("late-receipt", "receipt-timing", "late"),
        ]:
            with self.subTest(case=key):
                result = decision.evaluate(self.cases[key], 400000)
                self.assertEqual(result["confirmed_usd"], "410000")
                self.assertEqual(result["checks"][field], expected)
                self.assertEqual(result["status"], "checks-met" if key == "linked" else "issue")

    def test_unknown_and_outside_scope(self):
        for key in ("historical", "special-procedure", "unknown-sequence"):
            result = decision.evaluate(self.cases[key], 400000)
            self.assertEqual(result["status"], "manual-review")
            if key != "unknown-sequence":
                self.assertNotIn("confirmed_usd", result)

    def test_payment_boundary(self):
        case = self.cases["payment-gap"]
        self.assertEqual(decision.evaluate(case, 400000)["checks"]["payment"], "shortfall")
        self.assertEqual(decision.evaluate(dict(case, paid="400000"), 400000)["status"], "checks-met")

    def test_reject_extra_fields(self):
        case = dict(self.cases["linked"], extra="unexpected")
        with self.assertRaises(ValueError):
            check.validate([case], check.read("schemas/research-decision-cases.json"), "case")

    def test_reject_broken_provenance(self):
        path = "research/provenance.json"
        rows = check.read(path)
        rows[0]["sha256"] = "0" * 64
        with self.assertRaises(ValueError):
            research.verify(lambda name: rows if name == path else check.read(name),
                            check.validate, check.require, *check.check_data())

    def test_reject_missing_route_reference(self):
        path = "research/provenance.json"
        rows = check.read(path)[:-1]
        with self.assertRaises(ValueError):
            research.verify(lambda name: rows if name == path else check.read(name),
                            check.validate, check.require, *check.check_data())
