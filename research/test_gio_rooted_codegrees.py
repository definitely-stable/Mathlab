import copy
import unittest
from itertools import combinations
from gio_rooted_codegrees import (typed_completion, recover_missing, degree_cap_extract,
                                  sufficient_cap, rank_bounds, certificate)
from gio_rooted_codegree_verify import verify_extraction


class RootedCodegreeTests(unittest.TestCase):
    def test_typed_recovery_signatures(self):
        path=[(i,i+1) for i in range(5)]
        self.assertEqual(typed_completion(path),("D6",(0,5)))
        cycle=[(0,1),(1,2),(2,3),(0,3)]
        self.assertEqual(typed_completion(cycle+[(4,5)]),("BBo_produced",(4,5)))
        self.assertEqual(typed_completion(cycle[:3]+[(4,5)]*2),("BBo_produced",(0,3)))
        self.assertIsNone(typed_completion([(0,1),(1,2),(0,2),(3,4),(4,5)]))
        self.assertIsNone(typed_completion([(0,1),(1,2),(2,3),(0,4),(0,4)]))
        self.assertIsNone(typed_completion([(0,1)]*5))

    def test_synthetic_five_subset_exclusivity(self):
        # All deletions of one typed edge from every relabeling of a C6
        # and a C4 plus disjoint doubled edge over six symbols.
        from itertools import permutations
        d=[(i,(i+1)%6) for i in range(6)]
        b=[(0,1),(1,2),(2,3),(3,0),(4,5),(4,5)]
        seen={}
        for p in permutations(range(6)):
            for kind,full in (("D6",d),("BBo_produced",b)):
                pairs=[tuple(sorted((p[i],p[j]))) for i,j in full]
                for k,missing in enumerate(pairs):
                    five=tuple(sorted(pairs[:k]+pairs[k+1:]))
                    expected=(kind,missing)
                    self.assertEqual(typed_completion(five),expected)
                    if five in seen:
                        self.assertEqual(seen[five],expected)
                    seen[five]=expected

    def test_extraction_shortfall_and_mutations(self):
        e=sorted([(0,1,2,3,4,5),(0,6,7,8,9,10),(1,6,11,12,13,14)])
        row=degree_cap_extract(15,e,1,3)
        self.assertEqual(row["status"],"MAXIMAL_SHORTFALL")
        self.assertEqual(verify_extraction(15,e,row),1)
        for field,value in (("selected",[]),("saturated",[]),("status","TARGET_REACHED"),
                            ("loads",[0]*15),("deleted",[0])):
            bad=copy.deepcopy(row);bad[field]=value
            with self.assertRaises(ValueError):
                verify_extraction(15,e,bad)
        self.assertEqual(verify_extraction(15,e,degree_cap_extract(15,e,2,3)),3)

    def test_exhaustive_finite_resilience_implication(self):
        # Full 2^8 edge subfamilies; independently calculate worst deletion
        # count for budgets 0 and 1, all feasible targets from 1 to 3.
        pool=list(combinations(range(8),6))[:8]
        for bits in range(256):
            e=[x for j,x in enumerate(pool) if bits>>j&1]
            for budget in (0,1):
                masks=[()] + ([(i,) for i in range(8)] if budget else [])
                worst=min(sum(not set(z).intersection(x) for x in e) for z in masks)
                for target in range(1,min(3,worst)+1):
                    cap=sufficient_cap(target,budget)
                    row=degree_cap_extract(8,e,cap,target)
                    self.assertEqual(verify_extraction(8,e,row),target)
                    self.assertEqual(row["status"],"TARGET_REACHED")
        # Genuine nontrivial reduction on a complete six-uniform 12-vertex family.
        e=list(combinations(range(12),6))
        # Deleting any one owner leaves exactly C(11,6)=462 edges.
        row=degree_cap_extract(12,e,sufficient_cap(5,1),5)
        self.assertEqual(verify_extraction(12,e,row),5)

    def test_bound_and_input_controls(self):
        for s,t,D in ((2,4,9),(4,2,9),(3,3,12)):
            bounds=rank_bounds(s,t,D)
            self.assertEqual(bounds["5"]["union"],1)
            self.assertEqual(bounds["6"]["union"],1)
        self.assertEqual(sufficient_cap(5,1),15)
        self.assertEqual(sufficient_cap(1,100),1)
        for cap,target in ((0,1),(1,-1),(True,1)):
            with self.assertRaises(ValueError):
                degree_cap_extract(6,[tuple(range(6))],cap,target)
        with self.assertRaises(ValueError):
            recover_missing({"flags":[]},[0]*5)

    def test_real_geometry_and_parent_binding(self):
        c=certificate()
        self.assertFalse(c["general_ASET_exponent"])
        self.assertEqual(len(c["cases"]),8)
        self.assertEqual(sum(x["five_subsets"] for x in c["cases"]),23958)
        for x in c["cases"]:
            e=[tuple(z[1]) for z in x["edges"]]
            self.assertEqual(x["five_subsets"],6*len(e))
            self.assertEqual(x["rank_bounds"]["5"]["union"],1)
            self.assertEqual(sum(z["total"] for z in x["role_degrees"].values()),6*len(e))
            for z in x["extractions"]:
                verify_extraction(x["n"],e,z)


if __name__=="__main__":
    unittest.main()
