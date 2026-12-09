"""Independent exhaustive structural oracle and exact integer Fourier cross-check."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import Prefix, certificate as incremental
from frontier_c3_w38_progressive import frozen
from frontier_c3_exceptional_mass import flow_table, signs, compile_native as compile_events, event_census
from frontier_c3_anchored_motif_census import compile_native, census, exhaustive, contains_events
from frontier_c3_geometric_mass import compile_native as compile_partition, partition_census
from test_frontier_c3_minimal_cover import rows, ROOT

P=palette()


def show(q):
    def pairs(d):return [[list(k),v] for k,v in sorted(d.items())]
    if q["status"]!="COMPLETE":return {"status":q["status"]}
    return dict(status=q["status"],counts=q["counts"],hist=pairs(q["hist"]),
                classes=pairs(q["classes"]),weights=pairs(q["sign_weights"]) if q["sign_weights"] is not None else None,
                positive=pairs(q["positive_signs"]) if q["positive_signs"] is not None else None,
                expected=str(q["expected"]),nodes=q["nodes"],scans=q["scans"],
                orbits=q["orbits"],pruned=q["pruned"],closed=q["closed"])


class FrontierC3AnchoredMotifCensus(unittest.TestCase):
    def test_closed_partial_and_cross_word(self):
        # Four old/new rectangle supports close before size six. The two
        # remaining supports share coordinates with the closed subset.
        S=((0,1,6,7),(0,1,6,8),(0,2,6,7),(0,3,7,9),(0,3,8,9),(0,2,6,8))
        coord={0:0,1:63,2:64,3:65,6:66,7:67,8:126,9:127}
        T=tuple(tuple(coord[c] for c in s) for s in S)
        with TemporaryDirectory() as work:
            exe=compile_native(work);q=census(exe,128,66,T)
            self.assertEqual(q["motifs"],exhaustive(T))
            self.assertIn(tuple(range(6)),q["motifs"])
            self.assertGreater(q["closed"],0)
            for ids,v in q["weights"].items():
                self.assertEqual(v,tuple(flow_table([T[i] for i in ids])["counts"].values()))
            for key,cap in (("work_cap",q["charged_work"]),("motif_cap",len(q["motifs"])),("orbit_cap",q["orbits"])):
                self.assertEqual(census(exe,128,66,T,**{key:cap})["motifs"],q["motifs"])
                u=census(exe,128,66,T,**{key:cap-1})
                self.assertEqual(u["status"],"UNKNOWN")
                self.assertIsNone(u["motifs"]);self.assertIsNone(u["expected"])
            self.assertEqual(census(exe,128,66,T[-1:],work_cap=0,motif_cap=0,orbit_cap=0)["counts"],{2:0,3:0})

    def test_random_literal_and_order_invariance(self):
        rng=random.Random(941);pool=[a+b for a in combinations(range(5),2) for b in combinations(range(5,10),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for _ in range(16):
                S=rng.sample(pool,12)
                q=census(exe,10,5,S)
                self.assertEqual(q["motifs"],exhaustive(S))
                for ids in q["motifs"][:6]:
                    self.assertEqual(q["weights"][ids],tuple(flow_table([S[i] for i in ids])["counts"].values()))
                T=list(S[:-1]);rng.shuffle(T);T.append(S[-1])
                z=census(exe,10,5,T)
                self.assertEqual(q["hist"],z["hist"]);self.assertEqual(q["sign_weights"],z["sign_weights"])
                self.assertEqual(q["expected"],z["expected"])
                v=census(exe,10,5,S,weighted=False,orbit_cap=0)
                self.assertEqual(q["motifs"],v["motifs"]);self.assertIsNone(v["expected"])

    def test_genuine_w32_complete_weighted(self):
        fixture=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        g=model("W32","correlated");dim,S=rows(g,45);I=fixture["palette_indices"][:44]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ev=compile_events(work)
            q=census(exe,dim,g["aP"],S)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["motifs"],exhaustive(S))
            self.assertEqual(q["counts"],{2:24,3:15120})
            self.assertEqual(q["expected"],Fraction(10734191276,17596287801))
            for ids in q["motifs"][::max(1,len(q["motifs"])//24)]:
                self.assertEqual(q["weights"][ids],tuple(flow_table([S[i] for i in ids])["counts"].values()))
            z=event_census(ev,dim,g["aP"],S,I)
            self.assertEqual(z["exact_mass"],39)
            self.assertTrue(contains_events(q,z))
            print("ANCHORED W32 44",json.dumps(show(q)),flush=True)

    def test_genuine_larger_complete_weighted(self):
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"]
        g,I=frozen()
        cases=[(model("W33","correlated"),79,w33,{2:3,3:1292}),
               (model("W33","correlated"),159,w33,{2:23,3:36242}),
               (g,425,I,{2:10,3:663}),(g,768,I,{2:1,3:314})]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ev=compile_events(work);part=compile_partition(work)
            for g,n,I,expected in cases:
                dim,S=rows(g,n+1);split=g["aP"]
                q=census(exe,dim,split,S,work_cap=20_000_000,motif_cap=200_000)
                self.assertEqual(q["status"],"COMPLETE")
                self.assertEqual(q["counts"],expected)
                u=census(exe,dim,split,S,work_cap=20_000_000,motif_cap=200_000,weighted=False)
                self.assertEqual(u["motifs"],q["motifs"])
                self.assertIsNone(u["expected"])
                for ids in q["motifs"][::max(1,len(q["motifs"])//16)]:
                    self.assertEqual(q["weights"][ids],tuple(flow_table([S[i] for i in ids])["counts"].values()))
                z=event_census(ev,dim,split,S,I[:n])
                self.assertTrue(contains_events(q,z))
                p=partition_census(part,dim,split,S,I[:n])
                self.assertEqual(p["status"],"COMPLETE")
                for k in (2,3):
                    self.assertEqual(sum(v for (order,cl,_),v in q["classes"].items() if order==k and cl=="HH"),
                                     p["orders"][k]["structural_disjoint"])
                self.assertEqual(sum(q["classes"].values()),3*q["counts"][2]+10*q["counts"][3])
                print("ANCHORED",g["kind"],n,json.dumps(dict(show(q),realized=z["exact_mass"])),flush=True)


if __name__=="__main__":unittest.main()
