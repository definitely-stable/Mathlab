import copy
import unittest
from fractions import Fraction as Q
from itertools import combinations
from gio_low_triple_tails import certificate,formal_ledger,resilient_target
from gio_low_triple_tails_verify import verify,verify_ledger
from gio_rooted_codegrees import degree_cap_extract


class LowTripleTailTests(unittest.TestCase):
    def test_exact_fixtures(self):
        c=certificate();self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        self.assertEqual(sum(verify(x) for x in c["cases"]),1859)
        self.assertFalse(c["uniform_subquadratic_rank3"])
        for x in c["cases"]:
            for a,b in zip(x["receipts"],x["receipts"][1:]):
                self.assertLessEqual(set(a["retained"]),set(b["retained"]))

    def test_resilience_transfer_exhaustive(self):
        pool=list(combinations(range(8),6))[:8]
        for mask in range(256):
            E=[e for i,e in enumerate(pool) if mask>>i&1]
            for B in (0,1,2):
                base=min(sum(not set(e)&set(Z) for e in E)
                         for k in range(B+1) for Z in combinations(range(8),k))
                for bad in range(min(2,len(E))+1):
                    G=E[bad:];rec=resilient_target(base,bad,B)
                    T=rec["target"]
                    self.assertTrue(all(sum(not set(e)&set(Z) for e in G)>=T
                                        for k in range(B+1) for Z in combinations(range(8),k)))
                    self.assertEqual(degree_cap_extract(8,G,rec["cap"],T)["status"],"TARGET_REACHED")
        with self.assertRaises(ValueError):resilient_target(1,0,-1)

    def test_formal_constants(self):
        for b in (1,2,3):
            self.assertTrue(verify_ledger(formal_ledger(b)))
        z=formal_ledger(2,Q(3,2),Q(1,5));self.assertTrue(verify_ledger(z))
        for key,value in (("h","1"),("a","1"),("retained_coefficient","0"),("degree3_coefficient","1")):
            y=copy.deepcopy(z);y[key]=value
            with self.assertRaises(ValueError):verify_ledger(y)

    def test_mutations(self):
        x=certificate()["cases"][0]
        for key,value in (("gamma2",0),("path3_squared",0),("pencil_squared",0)):
            y=copy.deepcopy(x);y["moments"][key]=value
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["four"][0]["gamma"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["pencil"][0]["four_count"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][0]["removed_common"]+=1
        with self.assertRaises(ValueError):verify(y)

    def test_mixed_full_core(self):
        c=certificate()["cases"][-1]
        self.assertEqual(sum(k=="BBo_produced" for k,e in c["edges"]),77)
        self.assertTrue(any(k=="BBo_produced" and not set(e)<=set(c["core"]) for k,e in c["edges"]))
        self.assertTrue(c["anchors"] and c["pencil"])
        self.assertEqual(verify(c),77)


if __name__=="__main__":
    unittest.main()
