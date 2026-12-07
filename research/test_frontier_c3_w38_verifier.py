"""Independent partition census, full bounded sorting and negative certificates."""
import json
from pathlib import Path
from math import comb
from tempfile import TemporaryDirectory
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6
from frontier_c3_compressed_index import geometry_text,w38_model,certificate as compressed
from frontier_c3_incremental import certificate as incremental
from frontier_c3_w38_verifier import compile_native,native,signature_census,summarize

ROOT=Path(__file__).resolve().parents[1]/"docs/research/catalog"


def load(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def rows(geo):
    return tuple(tuple(map(int,s.split())) for s in geo.splitlines()[1:])


class FrontierC3W38Verifier(unittest.TestCase):
    def test_exact_bounded_certificates_and_census(self):
        I32=load("frontier-2026-c3-magnitude-w32.json")["palette_indices"]
        C=incremental()["fixtures"]
        fixtures=[("W32",model("W32","correlated"),I32),
                  *[(f["kind"],model(f["kind"],"correlated"),f["palette_indices"]) for f in C],
                  ("W38-prefix",w38_model(),compressed()["w38_prefix"]["palette_indices"])]
        card=load("frontier-2026-c3-w38-verifier.json")
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for name,g,I in fixtures:
                n=len(I);geo=geometry_text(g,range(n))
                for h in (2,3,4):
                    expected=next(f for f in card["observations"] if f["kind"]==name and f["h"]==h)
                    p=native(exe,geo,I,work,h=h,mode="plan")
                    self.assertEqual(p["status"],"PLAN_ONLY")
                    self.assertEqual(p["rows"],signature_census(rows(geo),I,h))
                    for key in ("totals","maximum","nonempty","checksum"):
                        self.assertEqual(p["summary"][key],tuple(expected[key]),(name,h,key))
                # Complete exact sort of every sum, one signature bucket at a time.
                z=native(exe,geo,I,work,h=4,bucket_cap=25_000)
                self.assertEqual(z["status"],"VERIFIED")
                self.assertEqual(z["checked"],tuple(comb(n,k) for k in (1,2,3)))
                self.assertEqual(z["rows"],p["rows"])
                peak=max(z["summary"]["maximum"])
                self.assertLessEqual(peak,25_000)
                short=native(exe,geo,I,work,h=4,bucket_cap=peak-1)
                self.assertEqual((short["status"],short["reason"]),("UNKNOWN","BUCKET_CAP"))
                short=native(exe,geo,I,work,h=4,bucket_cap=peak,sum_cap=sum(z["checked"])-1)
                self.assertEqual((short["status"],short["reason"]),("UNKNOWN","SUM_CAP"))

    def test_full_w38_diagnostic_plan_not_certificate(self):
        g=w38_model();geo=geometry_text(g);n=len(g["flags"])
        self.assertEqual(n,5265)
        I=(0,)*n # all 1111 diagnostic only; not a collision-free assignment
        expected=load("frontier-2026-c3-w38-verifier.json")["full_w38_diagnostic"]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            z=native(exe,geo,I,work,h=5,mode="plan")
            self.assertEqual(z["status"],"PLAN_ONLY")
            self.assertEqual(z["checked"],(0,0,0))
            for key in ("totals","maximum","nonempty","checksum"):
                self.assertEqual(z["summary"][key],tuple(expected[key]))
            self.assertEqual(z["pair_id_payload_bytes"],4*comb(n,2))
            self.assertEqual(z["key_payload_bytes"],32*7789344)
            # Refuse the full verification before building any pair index.
            p=native(exe,geo,I,work,h=5,pair_cap=comb(n,2)-1)
            self.assertEqual((p["status"],p["reason"],p["rows"]),("UNKNOWN","PAIR_CAP",None))

    def test_collisions_degenerate_signature_and_budget(self):
        geo="4 8\n0 1 4 5\n2 3 6 7\n0 1 6 7\n2 3 4 5\n"
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for h in (0,1,4):
                z=native(exe,geo,(0,)*4,work,h=h,original_ids=(10,20,30,40))
                self.assertEqual(z["status"],"COLLISION")
                self.assertEqual(z["witness"]["order"],2)
                self.assertEqual({frozenset(z["witness"][k]) for k in ("left","right")},
                                 {frozenset((10,20)),frozenset((30,40))})
            # Connected genuine D6, all 1111: 3v3 without a smaller disjoint trade.
            g=model("W32","correlated")
            ids=min(source_first_d6(g,set(range(len(g["flags"])))))
            geo=geometry_text(g,ids)
            z=native(exe,geo,(0,)*6,work,h=3,original_ids=ids)
            self.assertEqual((z["status"],z["witness"]["order"]),("COLLISION",3))
            self.assertEqual(set(z["witness"]["left"]+z["witness"]["right"]),set(ids))
            self.assertEqual(native(exe,geo,(0,)*6,work,h=3,plan_cap=0)["reason"],"PLAN_CAP")
            # All signatures equal at h=0, yet no false collision on a valid input.
            geo="3 12\n0 1 2 3\n4 5 6 7\n8 9 10 11\n"
            z=native(exe,geo,(0,)*3,work,h=0,bucket_cap=3,sum_cap=7)
            self.assertEqual((z["status"],z["checked"]),("VERIFIED",(3,3,1)))
            with self.assertRaises(ValueError):
                native(exe,geo,(0,0,-1),work)
            with self.assertRaises(ValueError):
                native(exe,geo,(0,)*3,work,h=7)


if __name__=="__main__":
    unittest.main()
