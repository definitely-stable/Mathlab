"""Offline frontier intake schema checks; not verification of external theorems."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "docs/research/catalog"

class TestFrontier2026(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((CAT / "frontier-2026.json").read_text(encoding="utf-8"))
        self.rows = self.data["entries"]
        self.lit = {x["id"] for x in json.loads((CAT / "literature.json").read_text(encoding="utf-8"))["entries"]}

    def test_schema_and_unique_identity(self):
        self.assertEqual(self.data["schema"], "mathlab.frontier-intake.v1")
        self.assertRegex(self.data["base_main_sha"], r"^[a-f0-9]{40}$")
        ids = [e["id"] for e in self.rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertGreaterEqual(len(ids), 45)
        for id_ in ids:
            self.assertRegex(id_, r"^F26-[A-Z0-9]+$")

    def test_no_proof_promotion(self):
        expected = {"PRIMARY_METADATA": "CANDIDATE_DEDUP_BEFORE_PROMOTION",
                    "AUTHOR_CLAIM": "QUARANTINE_CLAIM",
                    "WATCH_ONLY": "SOURCE_AUDIT_REQUIRED",
                    "OPEN_PROBLEM": "RESEARCH_QUESTION_ONLY",
                    "CLASSICAL_BASELINE": "CLASSICAL_METHOD_ONLY",
                    "EXISTING_LIT": "REUSE"}
        for row in self.rows:
            self.assertIs(row["full_proof_verified"], False)
            self.assertIs(row["transfer_verified"], False)
            self.assertEqual(row["disposition"], expected[row["evidence"]])
            self.assertIn(row["priority"], ("P0", "P1", "P2", "P3"))
            for k in ("title", "track", "summary_ru", "gate_ru"):
                self.assertTrue(row[k].strip())
            if row["source"] is not None:
                self.assertRegex(row["source"], r"^https://[^\s]+$")
            if row["evidence"] in ("PRIMARY_METADATA", "AUTHOR_CLAIM", "EXISTING_LIT"):
                self.assertIsNotNone(row["source"])
            self.assertTrue(all(type(i) is int and i > 0 for i in row["issues"]))

    def test_existing_lit_and_no_false_duplicate(self):
        for row in self.rows:
            self.assertTrue(set(row["canonical_lit"]) <= self.lit)
            self.assertEqual(bool(row["canonical_lit"]), row["evidence"] == "EXISTING_LIT")
        by_id = {r["id"]: r for r in self.rows}
        self.assertEqual(set(by_id["F26-CONTAINERS"]["canonical_lit"]),
                         {"LIT-366", "LIT-367", "LIT-368", "LIT-369"})
        self.assertEqual(by_id["F26-INDEP"]["canonical_lit"], [])
        self.assertEqual(by_id["F26-RH"]["disposition"], "QUARANTINE_CLAIM")
        self.assertEqual(by_id["F26-PNP"]["disposition"], "RESEARCH_QUESTION_ONLY")

    def test_index_coverage(self):
        page = (CAT / "FRONTIER-2026.md").read_text(encoding="utf-8")
        for row in self.rows:
            self.assertEqual(page.count("| " + row["id"] + ":"), 1)
        self.assertIn("frontier-2026.json", page)
        self.assertIn("FRONTIER-2026.md", (CAT / "README.md").read_text(encoding="utf-8"))

if __name__ == "__main__":
    unittest.main()
