import copy
import os
import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from gio_fractional_motifs import analyze, certificate
from gio_fractional_motif_verify import verify_case

USE_LP = os.environ.get("GIO_FRACTIONAL_LP")=="1"


class FractionalTests(unittest.TestCase):
    def test_triangle_and_integral_gap(self):
        edges = [(0,1,3,4,5,6),(1,2,7,8,9,10),(0,2,11,12,13,14)]
        c=analyze(15,range(15),edges,[],USE_LP)
        self.assertEqual(len(c["greedy_packing"]),1)
        self.assertEqual(Q(c["unweighted"]["lower"]),Q(3,2))
        if USE_LP:
            self.assertEqual(c["unweighted"]["status"],"EXACT")
            self.assertEqual(Q(c["weighted"]["lower"]),Q(3*5643,2))
        self.assertEqual(c["restricted_columns_lower"],2)
        self.assertEqual(c["pair_intersection_histogram"]["1"],3)

    def test_disjoint_and_empty(self):
        c=analyze(13,range(13),[tuple(range(6))],[tuple(range(6,12))],USE_LP)
        self.assertEqual(c["unweighted"]["lower"],"2")
        self.assertEqual(c["unweighted"]["upper"],"2")
        self.assertEqual(c["weighted"]["lower"],str(5643+5175))
        self.assertEqual(c["weighted"]["status"],"EXACT")
        e=analyze(3,range(3),[],[],USE_LP)
        self.assertEqual(e["weighted"]["upper"],"0")
        self.assertEqual(e["unweighted"]["status"],"EXACT")

    def test_exact_verifier_mutations(self):
        c=analyze(12,range(12),[tuple(range(6))],[tuple(range(6,12))],USE_LP)
        for field,value in (("lower","3"),("status","BOUNDED"),("primal",["2","1"]),
                            ("dual",["0"]*12),("primal",["-1","1"])):
            x=copy.deepcopy(c);x["unweighted"][field]=value
            with self.assertRaises(ValueError):
                verify_case(x)
        for field,value in (("graph_sha256","x"),("entropy_lower_nats","0"),
                            ("restricted_columns_lower",1),("greedy_packing",[0,0])):
            x=copy.deepcopy(c);x[field]=value
            with self.assertRaises(ValueError):
                verify_case(x)
        x=copy.deepcopy(c);x["pair_intersection_histogram"]["0"]=99
        with self.assertRaises(ValueError):
            verify_case(x)
        x=copy.deepcopy(c);x["D6"]=99
        with self.assertRaises(ValueError):
            verify_case(x)
        x=copy.deepcopy(c);x["codegrees"]["2"]["max_codegree"]=9
        with self.assertRaises(ValueError):
            verify_case(x)

    def test_exhaustive_small_intersection_patterns(self):
        # Exhaustive 2^8 subfamilies of real sixsets in eight synthetic IDs.
        pool=list(combinations(range(8),6))[:8]
        for mask in range(256):
            edges=[e for j,e in enumerate(pool) if mask>>j&1]
            c=analyze(8,range(8),edges,[],False)
            self.assertEqual(sum(c["pair_intersection_histogram"].values()),comb(len(edges),2))
            verify_case(c)

    def test_real_geometry_and_parent_regression(self):
        c=certificate(USE_LP)
        self.assertFalse(c["general_ASET_exponent"])
        cases={(x["kind"],x["scheme"],x["mask"]):x for x in c["cases"]}
        for kind,scheme,mask,d,b in (
            ("original-W32","lex","full",15,2),("original-W32","reverse","full",3,0),
            ("original-W32","correlated","full",1,0),("W33","lex","full",653,530),
            ("Qminus24","lex","full",466,378),("dualQminus42","lex","full",466,378),
            ("W34","lex","i%3==0",14,9)):
            x=cases[kind,scheme,mask]
            self.assertEqual((x["D6"],x["produced_BBo"]),(d,b))
            self.assertEqual(x["codegrees"]["6"]["max_codegree"],1)
            verify_case(x)
        self.assertEqual([len(cases["original-W32",s,"full"]["greedy_packing"])
                          for s in ("lex","reverse","correlated")],[3,2,1])
        full=cases["W33","lex","full"];sub=cases["W33","lex","max_degree_singleton"]
        self.assertEqual(sub["edges"],[e for e in full["edges"] if sub["removed"] not in e[1]])
        for key in ("unweighted","weighted"):
            self.assertLessEqual(Q(sub[key]["lower"]),Q(full[key]["upper"]))
        if USE_LP:
            # At least the simplest real cases must close with exact matching certificates.
            for s in ("reverse","correlated"):
                self.assertEqual(cases["original-W32",s,"full"]["unweighted"]["status"],"EXACT")


if __name__=="__main__":
    unittest.main()
