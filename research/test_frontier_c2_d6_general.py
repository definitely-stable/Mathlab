"""Independent C2-D6-general finite checks; no asymptotic extrapolation."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
import unittest

from gio_generalized_gq import model
from hyp105_aa4_branch_a_integrated_referee import physical_d6
from frontier_c2_d6_general import (blowup_bundles,star_cycle_witnesses,
    transversal_probability,bundle_obstruction,arc_certificate,scale_caps,gap_bounds)


def girth_at_least_eight(edges):
    adj=defaultdict(set)
    for u,v in edges:
        adj[u].add(v);adj[v].add(u)
    for u in adj:
        def dfs(path):
            for v in adj[path[-1]]:
                if v==u and 3<=len(path)<=6:
                    return False
                if v not in path and len(path)<6 and not dfs(path+(v,)):
                    return False
            return True
        if not dfs((u,)):
            return False
    return True


class FrontierD6General(unittest.TestCase):
    def test_base_girth_and_transversals(self):
        for kind in ("W32","W33","W34"):
            g=model(kind,"correlated")
            base=[((0,p),(1,l)) for p,l in g["flags"]]
            self.assertTrue(girth_at_least_eight(base))
            z=blowup_bundles(g,3)
            self.assertEqual(z["m"],9*len(base))
            self.assertEqual(z["n"],6*len(g["f"]))
            self.assertEqual(set(Counter(v for e in z["edge_bundle"] for v in e).values()),{z["degree"]})
            # Different independent one-per-bundle choices (bounded examples).
            for shift in range(3):
                choice=[edges[(i*7+shift)%len(edges)] for i,edges in z["bundles"].items()]
                self.assertTrue(girth_at_least_eight(choice))

    def test_star_cycles_and_bundle_obstruction(self):
        for kind in ("W32","W33","W34"):
            g=model(kind,"lex")
            z=blowup_bundles(g,3)
            for gone in ((),tuple(z["edge_bundle"])[:z["m0"]//4]):
                w=star_cycle_witnesses(g,3,gone)
                self.assertEqual(len(w["cycles"]),sum(n*(n-1)*(n-2)//6 for n in w["intact"].values()))
                self.assertGreaterEqual(len(w["cycles"]),w["lower"])
                a=bundle_obstruction(w["cycles"],z["edge_bundle"],3)
                counts=Counter(pair for e in w["cycles"] for pair in combinations(e,2))
                self.assertGreaterEqual(max(counts.values(),default=0),a["pair_lower"])
                self.assertGreaterEqual(a["local2_sum"],a["local2_sum_lower"])
                self.assertTrue(all(not set(e)&set(gone) for e in w["cycles"]))
            self.assertGreater(len(star_cycle_witnesses(g,3)["cycles"]),0)

    def test_exact_transversal_probability(self):
        for retained in product(range(4),repeat=3):
            x=transversal_probability(3,retained)
            direct=sum(all(i<n for i,n in zip(row,retained)) for row in product(range(3),repeat=3))
            self.assertEqual(x["probability"],Q(direct,27))
            self.assertEqual(x["log_cover_lower"],Q(9-sum(retained),3))
        with self.assertRaises(ValueError):
            transversal_probability(3,[4])

    def test_literal_arc_gate(self):
        total=0
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%2==0}
            rows=physical_d6(g,A)
            total+=len(rows)
            for caps in ({l:1 for l in range(1,6)},scale_caps(min(g["s"],g["t"])),
                         {1:1,2:10**6,3:10**6,4:10**6,5:10**6}):
                x=arc_certificate(g,A,caps,rows)
                # Independent enumeration of oriented arcs by modular indices.
                direct=defaultdict(set)
                uses=defaultdict(set)
                for ids,cycle in rows.items():
                    for l in range(1,6):
                        for i,j in product(range(6),(-1,1)):
                            arc=tuple(cycle[(i+k*j)%6] for k in range(l+1))
                            key=(l,arc[0],arc[-1])
                            direct[key].add(arc)
                            uses[key].add(ids)
                self.assertEqual(x["books"],{k:len(v) for k,v in direct.items()})
                bad={k for k,v in direct.items() if len(v)>caps[k[0]]}
                removed=set().union(*(uses[k] for k in bad)) if bad else set()
                self.assertEqual(set(x["after"]),set(rows)-removed)
                self.assertEqual(x["exact_union_loss"],len(removed))
                for j in range(1,7):
                    c=Counter(z for e in x["after"] for z in combinations(e,j))
                    self.assertEqual(x["actual"][j],max(c.values(),default=0))
                    self.assertLessEqual(x["actual"][j],x["upper"][j])
                self.assertGreaterEqual(len(x["after"]),x["lower"])
        self.assertGreater(total,0)

    def test_gap_arithmetic(self):
        for r in (1,2,31,10**20):
            caps=scale_caps(r)
            u=0
            # recover integer fifth root from the exact scale cap
            lo,hi=0,r+1
            while hi-lo>1:
                mid=(lo+hi)//2
                if mid**5<=r*r:
                    lo=mid
                else:
                    hi=mid
            u=lo
            self.assertEqual(caps,{l:1 if l==1 else u**l for l in range(1,6)})
            g=gap_bounds(caps)
            self.assertEqual(g[1],24*u**5)
            self.assertEqual(g[5],720*4**5)
            self.assertEqual(g[6],1)
            for j in range(1,6):
                self.assertLessEqual(g[j],720*4**j*u**(6-j))
        with self.assertRaises(ValueError):
            gap_bounds({l:2 for l in range(1,6)})


if __name__=="__main__":
    unittest.main()
