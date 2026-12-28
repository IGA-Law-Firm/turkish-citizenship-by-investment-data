import sys
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts/validate"))
import check

class IndexTests(unittest.TestCase):
    def setUp(self):
        self.schema=check.read("schemas/records.json")
        self.row=check.read("data/citizenship-investment-routes.json")[0]

    def test_reject_invalid_records(self):
        for key, value in [("last_source_checked","2026-02-30"),("record_id",""),("language","tr"),
                           ("source_ids",[]),("rights_status","unrestricted"),("factual_summary","unexpected")]:
            with self.subTest(field=key), self.assertRaises(ValueError):
                check.validate([dict(self.row,**{key:value})],self.schema,"record")

    def test_missing_required_field(self):
        del self.row["record_id"]
        with self.assertRaises(ValueError):
            check.validate([self.row],self.schema,"record")

    def test_source_consistency(self):
        check.check_data()

    def test_review_dates_and_source_coverage(self):
        records, sources = check.check_data()
        reviewed = check.check_reviews(records, sources)
        self.assertEqual(len(reviewed), 8)
        self.assertEqual(len([r for r in records.values() if r["last_source_checked"]]), 101)
        records[reviewed[0]]["last_source_checked"] = None
        with self.assertRaises(ValueError):
            check.check_reviews(records, sources)

    def test_metadata(self):
        check.check_metadata()

    def test_profile_rejects_extra_registration_fields(self):
        from unittest.mock import patch
        read = check.read
        identity = read("metadata/identity.json")
        identity["profile"]["registration_number"] = "example"
        with patch.object(check, "read", side_effect=lambda path: identity if path == "metadata/identity.json" else read(path)):
            with self.assertRaisesRegex(ValueError, "Public profile fields"):
                check.check_metadata()
