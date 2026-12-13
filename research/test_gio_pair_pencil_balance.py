import copy
import unittest
from fractions import Fraction as Q
from gio_pair_pencil_balance import certificate,formal_ledger,pair_roles,pencil_counts,caps
from gio_pair_pencil_verify import verify,verify_ledger
from collections import Counter


class PairPencilTests(unittest.TestCase):
    def test_role_partition(self):
        self.assertEqual(Counter(k for _,k in pair_roles((0,1,2),(3,4,5))),
            {"AA":3,"RR":3,"middle_anchor_middle_residual":1,"middle_anchor_outer_residual":2,
             "outer_anchor_middle_residual":2,"outer_anchor_outer_residual":4})

    def test_fixtures(self):
        c=certificate();self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        self.assertEqual(sum(verify(x) for x in c["cases"]),1859)
        for x in c["cases"]:
            for a,b in zip(x["receipts"],x["receipts"][1:]):
                self.assertLessEqual(set(a["retained"]),set(b["retained"]))

    def test_full_core(self):
        x=certificate()["cases"][-1]
        self.assertTrue(any(not set(z["anchors"])<=set(x["core"]) for z in x["records"]))
        self.assertEqual(verify(x),77)

    def test_ledger(self):
        for b in (1,2,3):self.assertTrue(verify_ledger(formal_ledger(b)))
        z=formal_ledger(2,Q(3,2),Q(1,5));self.assertTrue(verify_ledger(z))
        for key,value in (("H","1"),("pencil_coefficient","0"),("degree2_coefficient","1")):
            y=copy.deepcopy(z);y[key]=value
            with self.assertRaises(ValueError):verify_ledger(y)

    def test_mutations(self):
        x=certificate()["cases"][0]
        for key,value in (("energy",0),("coordinate_cap",0),("anchor_squared",0)):
            y=copy.deepcopy(x);y[key]=value
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["records"][0]["pencil_max"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][0]["bad_projections"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][0]["role_caps"]["AA"]+=1
        with self.assertRaises(ValueError):verify(y)


if __name__=="__main__":unittest.main()
