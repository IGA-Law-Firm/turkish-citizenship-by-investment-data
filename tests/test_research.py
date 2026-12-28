import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/validate"))
import check
import research


class ResearchTests(unittest.TestCase):
    def setUp(self):
        self.records, self.references = check.check_data()

    def verify(self, changes):
        def read(path):
            return changes[path] if path in changes else check.read(path)
        return research.verify(read, check.validate, check.require, self.records, self.references)

    def test_reject_expanded_licence_scope(self):
        paths = check.scan()
        for name, value in [("metadata/identity.json", "CC-BY-4.0"),
                            ("tests/test_index.py", "CC-BY-4.0"),
                            ("research/findings.json", "MIT")]:
            scope = check.read(check.RIGHTS)
            scope["files"][name] = value
            with self.subTest(path=name), self.assertRaises(ValueError):
                check.check_rights(paths, scope)
        with self.assertRaises(ValueError):
            check.check_rights(dict(paths, extra="unclassified"), check.read(check.RIGHTS))

    def test_release(self):
        self.assertEqual(self.verify({})["routes"], 7)

    def test_reject_incorrect_review_status_and_unlinked_records(self):
        path = "research/findings.json"
        for field, value in [("legal_review_status", "approved"), ("reviewer_id", "unverified"),
                             ("rights_status", "approved"), ("review_scope", "all"),
                             ("related_record_ids", ["unknown"]), ("website_record_url", "https://example.org"),
                             ("effective_from", "2027-01-01"), ("legal_basis", [])]:
            rows = check.read(path)
            rows[0][field] = value
            with self.subTest(field=field), self.assertRaises((ValueError, KeyError)):
                self.verify({path: rows})

    def test_reject_wrong_source(self):
        path = "research/sources.json"
        rows = check.read(path)
        rows[0]["url"] = "https://www.mevzuat.gov.tr.example.org/invalid"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_reject_wrong_route_unit(self):
        path = "research/routes.json"
        rows = check.read(path)
        rows[0]["unit"] = "jobs"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_reject_pooled_caps(self):
        path = "research/examples.json"
        rows = check.read(path)
        rows[0]["confirmed"] = "420000"
        rows[0]["amount_test"] = "met"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_reject_underpayment(self):
        path = "research/examples.json"
        rows = check.read(path)
        rows[-1]["amount_test"] = "met"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_reject_unresolved_issue_as_settled(self):
        path = "research/findings.json"
        rows = check.read(path)
        unresolved = next(row for row in rows if row["record_id"] == "evidence-compliance")
        unresolved["information_status"] = "research-note"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_reject_real_case(self):
        path = "research/examples.json"
        rows = check.read(path)
        rows[0]["kind"] = "actual"
        with self.assertRaises(ValueError):
            self.verify({path: rows})

    def test_authentication_scope_and_source_integrity(self):
        path = "research/authentication.json"
        for field, value in [
            ("exclusions", "All local procedures covered."),
            ("related_record_ids", ["apostille-lb", "apostille-jo"]),
            ("sha256", "0" * 64),
            ("url", "https://example.org/guide.pdf"),
            ("legal_review_status", "approved"),
        ]:
            rows = check.read(path)
            rows[1][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.verify({path: rows})

    def test_compliance_requires_inquiry_and_effect_provisions(self):
        path = "research/findings.json"
        rows = check.read(path)
        finding = next(row for row in rows if row["record_id"] == "evidence-compliance")
        finding["legal_basis"][-1]["locator"] = "Art. 20(2)(b)"
        with self.assertRaisesRegex(ValueError, "evidence-compliance"):
            self.verify({path: rows})
