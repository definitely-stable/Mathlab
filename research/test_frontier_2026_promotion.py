"""Check Frontier B canonical promotion, not external proof validity."""
import json
import unittest
from pathlib import Path

CAT = Path(__file__).resolve().parents[1] / "docs/research/catalog"

class TestFrontierPromotion(unittest.TestCase):
    def test_receipt_and_source_boundaries(self):
        def read(name):
            return json.loads((CAT / name).read_text(encoding="utf-8"))
        p = read("frontier-2026-promotion.json")
        lit = {e["id"]: e for e in read("literature.json")["entries"]}
        atlas = {e["id"]: e for e in read("frontier-2026.json")["entries"]}
        self.assertEqual(p["schema"], "mathlab.frontier-promotion.v1")
        self.assertEqual(len(p["records"]), 8)
        self.assertEqual(len(lit), p["new_count"])
        self.assertEqual(p["new_count"] - p["previous_count"], 8)
        self.assertEqual(len({e["lit_id"] for e in p["records"]}), 8)
        for e in p["records"]:
            self.assertIn(e["frontier_id"], atlas)
            self.assertEqual(lit[e["lit_id"]]["identity"], e["identity"])
            self.assertIs(lit[e["lit_id"]]["full_proof_verified"], False)
            self.assertIs(e["transfer_verified"], False)
            self.assertIs(e["full_proof_verified"], False)
            self.assertEqual(lit[e["lit_id"]]["mentioned_in"][0]["source_sha"], p["parent_sha"])
        self.assertEqual(lit["LIT-405"]["identity"], "arxiv:2409.19908")
        self.assertNotEqual(lit["LIT-367"]["identity"], lit["LIT-405"]["identity"])
        self.assertTrue(set(p["reuse"]) <= set(lit))
        self.assertNotIn("F26-RH", {e["frontier_id"] for e in p["records"]})

    def test_exact_historical_identity_manifest(self):
        manifest = json.loads((CAT / "frontier-2026-b-legacy-identities.json").read_text(encoding="utf-8"))
        rows = json.loads((CAT / "literature.json").read_text(encoding="utf-8"))["entries"]
        self.assertEqual(manifest["source_sha"], "0be0ffe3938fb174cda9c86b9fa3ef2c9a6d984c")
        prior = {e["id"]: e for e in manifest["entries"]}
        self.assertEqual(len(prior), 401)
        old = {e["id"]: {"id": e["id"], "identity": e["identity"],
                         "alternate_identities": e.get("alternate_identities", [])}
               for e in rows if int(e["id"][4:]) <= 402}
        self.assertEqual(old, prior)
        self.assertEqual({e["id"] for e in rows} - set(prior),
                         {f"LIT-{i:03d}" for i in range(403, 411)})

if __name__ == "__main__":
    unittest.main()
