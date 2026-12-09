"""Typed marginal join versus independent full triple stream and zero-key controls."""
from itertools import combinations, product
from math import comb
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental, Prefix
from frontier_c3_compressed_index import geometry_text
from frontier_c3_w38_progressive import frozen
from frontier_c3_quotient_energy import compile_native as compile_reference, census as reference
from frontier_c3_marginal_high_cover import compile_native as compile_parent, census as parent
from frontier_c3_minimal_cover import (compile_native, census, high_bounds, no_c4_second_envelope,
    joint_bounds, girth8_edge_envelope, gq_bounds, TRIPLES, STARS, CLAUSES, PAIRS, QUADS, ALL,
    ids, valid_cover, cardinality_certificate, best_star, weighted_optimum)

ROOT=Path(__file__).resolve().parents[1]
P=palette()


def rows(g,n):
    x=geometry_text(g,range(n)).splitlines()
    return int(x[0].split()[1]),tuple(tuple(map(int,l.split())) for l in x[1:])


def equivalent(test,q,z):
    test.assertEqual(q["status"],"COMPLETE")
    test.assertEqual(z["status"],"COMPLETE")
    # Compare every fibre moment row as a multiset, not just aggregate mass.
    test.assertEqual(sorted(q["rows"]),sorted(z["rows"]))
    for key in ("orders","correction","exact_mass","upper","guaranteed_allowed",
                "matched_rows","projection_keys","max_fibre"):
        test.assertEqual(q[key],z[key],key)
    test.assertEqual(q["universe_subsets"],z["subsets"])


class FrontierC3MinimalCover(unittest.TestCase):
    def test_exact_cardinality_and_partition_characterization(self):
        self.assertEqual((len(TRIPLES),len(PAIRS),len(QUADS)),(48,216,36))
        z=cardinality_certificate()
        self.assertEqual(z["minimum"],30);self.assertEqual(z["maximal_count"],6616)
        partitions=set()
        for assignment in product(range(3),repeat=8):
            b=tuple(sum(1<<i for i,x in enumerate(assignment) if x==j) for j in range(3))
            if all((t&15).bit_count()<=2 and (t&240).bit_count()<=2 for t in b):
                partitions.add(tuple(sorted(b)))
        self.assertEqual(len(partitions),486)
        from collections import Counter
        self.assertEqual(Counter(tuple(sorted((t.bit_count() for t in b),reverse=True)) for b in partitions),
                         {(4,4,0):18,(4,3,1):144,(4,2,2):108,(3,3,2):216})
        # Compare minimal clause family obtained directly from all partitions.
        raw={sum(1<<i for i,t in enumerate(TRIPLES) if any(t&u==t for u in b))
             for b in partitions}
        minimal={c for c in raw if not any(d!=c and d&c==d for d in raw)}
        self.assertEqual(minimal,set(CLAUSES))
        for s in STARS:
            self.assertTrue(all(s&c for c in raw))
            for j in ids(s):self.assertFalse(valid_cover(s^(1<<j)))
        print("CARDINALITY",json.dumps(z),flush=True)

    def test_weighted_nonstar_and_exact_bounded_solver(self):
        # Three pairwise intersecting costly triples, no common slot.
        heavy=[(1<<0)|(1<<1)|(1<<4),(1<<0)|(1<<2)|(1<<5),(1<<1)|(1<<2)|(1<<6)]
        w=tuple(int(t in heavy) for t in TRIPLES)
        self.assertEqual(best_star(w)["cost"],1)
        z=weighted_optimum(w)
        self.assertEqual((z["status"],z["optimum"]),("OPTIMAL",0))
        self.assertEqual(weighted_optimum(w,node_cap=0)["status"],"UNKNOWN")
        self.assertIsNone(weighted_optimum(w,node_cap=0)["optimum"])
        rng=random.Random(926)
        for _ in range(10):
            active=rng.sample(range(48),12)
            w=tuple(rng.randrange(1,8) if i in active else 0 for i in range(48))
            free=ALL^sum(1<<i for i in active)
            brute=min(sum(w[j] for j in ids(m)) for bits in range(1<<12)
                      for m in (free|sum(1<<i for k,i in enumerate(active) if bits&(1<<k)),)
                      if valid_cover(m))
            z=weighted_optimum(w)
            self.assertEqual((z["status"],z["optimum"]),("OPTIMAL",brute))
        self.assertEqual(best_star([1]*48)["cost"],30)

    def test_literal_weighted_cover_bound(self):
        rng=random.Random(925)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        for _ in range(40):
            S=rng.sample(pool,rng.randrange(1,60))
            z=high_bounds(12,6,S)
            anchor=set(S[-1]);old=list(map(set,S[:-1]))
            work=0;one=0
            for a,b in combinations(old,2):
                v=(a|b)-anchor
                p=sum(c<6 for c in v);l=len(v)-p
                if p==4 and l==4:
                    work+=sum(comb(len(e&v),3) for e in old)
                elif p==4 or l==4:
                    one+=1
            self.assertLessEqual(work,z["triple_cap"])
            self.assertLessEqual(one,z["single_high_cap"])

    def test_forced_double_high_actual_collision(self):
        # Both old pair columns and new support partition the 12 slots.
        # The representing triple has required coverage (3,3,2), no
        # single owner covers all four of its slots in the target.
        S=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
        j=P.index((1,1,1,1));I=(j,)*5
        old=Prefix(12)
        for i in range(5):self.assertTrue(old.append(i,S[i],P[j])["accepted"])
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_reference(work)
            q=census(exe,12,6,S,I,force_triple=True)
            equivalent(self,q,reference(ref,12,S,I))
            self.assertGreater(q["double_high"],0)
            self.assertEqual(q["triple_chosen"],q["double_high"])
            self.assertGreaterEqual(q["exact_mass"],1)
            self.assertEqual(q["double_high_visits"],q["star_visits"])

    def test_joint_support_bound_independent_pair_census(self):
        rng=random.Random(921)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        for _ in range(60):
            S=rng.sample(pool,rng.randrange(1,70))
            z=joint_bounds(12,6,S)
            P=set(S[-1][:2]);L=set(S[-1][2:])
            count=0
            for a,b in combinations(S[:-1],2):
                ap,bp=set(a[:2]),set(b[:2]);al,bl=set(a[2:]),set(b[2:])
                if (P&(ap|bp) or ap&bp) and (L&(al|bl) or al&bl):
                    count+=1
            self.assertLessEqual(count,z["low_joint_cap"])
        self.assertTrue(girth8_edge_envelope(0,0,0))
        self.assertFalse(girth8_edge_envelope(64,64,4096))

    def test_actual_gq_mixed_cells(self):
        g,_=frozen()
        for g in (model("W32","correlated"),model("W33","correlated"),g):
            from collections import Counter
            S=tuple(tuple(g["f"][p])+tuple(c+g["aP"] for c in g["g"][l]) for p,l in g["flags"])
            points=Counter(c for pair in g["f"] for c in pair)
            lines=Counter(c+g["aP"] for pair in g["g"] for c in pair)
            mixed=Counter((p,l) for s in S for p in s[:2] for l in s[2:])
            self.assertEqual(sum(mixed.values()),4*len(S))
            for (p,l),e in mixed.items():
                self.assertTrue(girth8_edge_envelope(points[p],lines[l],e))
            T=Counter(x for s in S for x in combinations(sorted(s),3))
            T2=sum(v*v for v in T.values())
            self.assertLessEqual(T2,no_c4_second_envelope(g,len(S)))
            print("MIXED",g["kind"],max(mixed.values()),"T2",T2,
                  "cap",no_c4_second_envelope(g,len(S)),flush=True)

    def test_zero_projection_positive_and_budget(self):
        # First pair projects to zero, as does the old triple (0,2,3).
        # Independent literal subset census confirms old prefix validity.
        S=((0,2,4,6),(1,2,4,7),(0,2,4,7),(1,2,4,6),(0,1,6,7))
        I=tuple(P.index(p) for p in ((1,1,1,1),(2,4,4,4),(1,2,2,4),(4,2,2,1)))
        old=Prefix(8)
        for i in range(4):
            self.assertTrue(old.append(i,S[i],P[I[i]])["accepted"])
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_reference(work)
            q=census(exe,8,4,S,I);z=reference(ref,8,S,I)
            equivalent(self,q,z)
            self.assertEqual(q["zero"],1)
            self.assertGreaterEqual(q["orders"][3]["raw"],1)
            self.assertEqual(census(exe,8,4,S,I,matched_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,8,4,S,I,pair_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,8,4,S,I,work_cap=0)["status"],"UNKNOWN")
            self.assertEqual(census(exe,8,4,S[-1:],(),pair_cap=0,work_cap=0,
                                    matched_cap=0)["exact_mass"],0)
            with self.assertRaises(ValueError):
                census(exe,8,4,S[:-1]+((0,1,2,7),),I)
            with self.assertRaises(ValueError):
                census(exe,8,4,S[:-1]+(S[0],),I)

    def test_small_random_certified_prefixes(self):
        rng=random.Random(920)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_reference(work)
            for _ in range(12):
                candidates=rng.sample(pool,18)
                old=Prefix(12);S=[];I=[]
                for s in candidates[:-1]:
                    j=rng.randrange(51)
                    if old.append(len(S),s,P[j])["accepted"]:
                        S.append(s);I.append(j)
                S.append(candidates[-1])
                equivalent(self,census(exe,12,6,S,I),reference(ref,12,S,I))

    def test_genuine_fibres_and_typed_work(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"]),
               (model("W33","correlated"),79,w33["palette_indices"]),
               (model("W33","correlated"),159,w33["palette_indices"]),
               (g,425,I),(g,768,I)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work)
            for g,n,I in cases:
                dim,S=rows(g,n+1)
                q=census(exe,dim,g["aP"],S,I[:n]);z=parent(ref,dim,g["aP"],S,I[:n])
                equivalent(self,q,dict(z,subsets=z["universe_subsets"]))
                self.assertEqual(q["old_adaptive"],z["visits"])
                self.assertEqual(q["parent_visits"],z["parent_visits"])
                self.assertEqual(q["triple_visits"],z["triple_visits"])
                self.assertEqual(q["baseline_visits"],z["baseline_visits"])
                self.assertLessEqual(q["T2"],no_c4_second_envelope(g,n))
                self.assertLessEqual(q["visits"],z["visits"])
                self.assertLessEqual(q["low"],q["joint_bounds"]["low_joint_cap"])
                bound=gq_bounds(g)
                self.assertLessEqual(q["D"],bound["D"])
                self.assertLessEqual(q["K"],bound["K"])
                if n<len(I):self.assertLess(q["exact_mass"],51)
                print("TYPED",g["kind"],n,json.dumps({k:q[k] for k in (
                    "universe_subsets","projection_keys","matched_rows","D","K","high","low","zero",
                    "visits","lookups","join_rows","charged_work","visit_cap","exact_mass",
                    "M","baseline_visits","low_visits","mixed_covers","improved_targets","joint_bounds",
                    "parent_visits","double_high","double_high_visits","double_high_parent",
                    "triple_visits","triple_chosen","T2","old_adaptive","star_visits","star_chosen",
                    "selection_probes","selection_adds")}),flush=True)


if __name__=="__main__":
    unittest.main()
