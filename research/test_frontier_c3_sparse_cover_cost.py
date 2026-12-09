"""Sparse pencil exactness, cross-word boundaries and explicit selection caps."""
from itertools import combinations
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental, Prefix
from frontier_c3_w38_progressive import frozen
from frontier_c3_minimal_cover import compile_native as compile_parent, census as parent, best_star, TRIPLES
from frontier_c3_quotient_energy import compile_native as compile_reference, census as reference
from frontier_c3_sparse_cover_cost import compile_native, census
from test_frontier_c3_minimal_cover import rows, equivalent, ROOT

P=palette()
LEDGER=("visits","lookups","join_rows","charged_work","parent_visits","baseline_visits",
        "old_adaptive","double_high","double_high_visits","double_high_parent",
        "triple_visits","triple_chosen","T2","star_visits","star_chosen",
        "low_visits","mixed_covers","improved_targets")


def compare(test,q,z):
    equivalent(test,q,dict(z,subsets=z["universe_subsets"]))
    for k in LEDGER:test.assertEqual(q[k],z[k],k)
    test.assertEqual(q["selection_probes"]*4,z["selection_probes"])
    test.assertLessEqual(q["selection_adds"],z["selection_adds"])


def literal_costs(S):
    """Literal owner subsets; independent of native rank and pencil layout."""
    from collections import Counter
    old=S[:-1];anchor=set(S[-1])
    t=Counter(x for s in old for x in combinations(sorted(s),3))
    hh=total=stars=nonzero=0
    for a,b in combinations(old,2):
        u=sorted((set(a)|set(b))-anchor)
        if len(u)!=8:continue
        # Both typed weights four, no projection cancellation possible.
        w=[t[tuple(u[i] for i in range(8) if mask&(1<<i))] for mask in TRIPLES]
        z=best_star(w);hh+=1;total+=z["total"];stars+=z["cost"]
        nonzero+=sum(x>0 for x in w)
    return hh,total,stars,nonzero


class FrontierC3SparseCoverCost(unittest.TestCase):
    def test_cross_word_forced_collision_and_caps(self):
        base=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
        coord=(0,1,63,64,65,66,67,68,95,96,126,127)
        S=tuple(tuple(coord[c] for c in s) for s in base)
        j=P.index((1,1,1,1));I=(j,)*5
        old=Prefix(12)
        for i in range(5):self.assertTrue(old.append(i,base[i],P[j])["accepted"])
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work);dense=compile_reference(work)
            q=census(exe,128,67,S,I,force_triple=True)
            z=parent(ref,128,67,S,I,force_triple=True)
            compare(self,q,z);equivalent(self,q,reference(dense,128,S,I))
            self.assertGreater(q["exact_mass"],0)
            self.assertGreater(q["selection_nonzero"],0)
            cap=q["selection_work"]
            self.assertEqual(census(exe,128,67,S,I,force_triple=True,selection_cap=cap)["status"],"COMPLETE")
            for c in (0,cap-1):
                u=census(exe,128,67,S,I,force_triple=True,selection_cap=c)
                self.assertEqual(u["status"],"UNKNOWN");self.assertIsNone(u["exact_mass"])
            for kw in (dict(pair_cap=0),dict(work_cap=0),dict(matched_cap=0)):
                self.assertEqual(census(exe,128,67,S,I,**kw)["status"],"UNKNOWN")
            self.assertEqual(census(exe,128,67,S[-1:],(),selection_cap=0)["exact_mass"],0)
            with self.assertRaises(ValueError):census(exe,128,67,S,I,selection_cap=-1)

    def test_random_certified_prefixes(self):
        rng=random.Random(929)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work);dense=compile_reference(work)
            for _ in range(12):
                candidates=rng.sample(pool,22)
                old=Prefix(12);S=[];I=[]
                for s in candidates[:-1]:
                    j=rng.randrange(51)
                    if old.append(len(S),s,P[j])["accepted"]:S.append(s);I.append(j)
                S.append(candidates[-1])
                for forced in (False,True):
                    q=census(exe,12,6,S,I,force_triple=forced)
                    compare(self,q,parent(ref,12,6,S,I,force_triple=forced))
                    equivalent(self,q,reference(dense,12,S,I))

    def test_genuine_sparse_ledger(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"]),
               (model("W33","correlated"),79,w33["palette_indices"]),
               (model("W33","correlated"),159,w33["palette_indices"]),(g,425,I),(g,768,I)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work)
            for g,n,I in cases:
                dim,S=rows(g,n+1)
                q=census(exe,dim,g["aP"],S,I[:n]);z=parent(ref,dim,g["aP"],S,I[:n])
                compare(self,q,z)
                # Full HH targets have 8 nonzero slots. Distinct projected
                # keys can merge representative pairs, so literal census
                # is an upper; equality when all pairs have distinct keys.
                hh,total,stars,nz=literal_costs(S)
                for k,v in (("double_high",hh),("triple_visits",total),
                            ("star_visits",stars),("selection_nonzero",nz)):
                    self.assertLessEqual(q[k],v)
                    if q["projection_keys"]==q["universe_subsets"][1]:self.assertEqual(q[k],v)
                print("SPARSE",g["kind"],n,json.dumps({k:q[k] for k in LEDGER+(
                    "selection_probes","selection_nonzero","selection_adds","mask_ands",
                    "rank_queries","selection_work","selected_nonempty","nonempty_keys")}
                    | {"old_probes":z["selection_probes"],"old_adds":z["selection_adds"],
                       "exact_mass":q["exact_mass"]}),flush=True)


if __name__=="__main__":unittest.main()
