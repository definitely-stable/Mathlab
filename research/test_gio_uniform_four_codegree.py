import copy
import unittest
from fractions import Fraction as Q
from gio_uniform_four_codegree import certificate,exponents,floor_power,formal_ledger,split
from gio_uniform_four_codegree_verify import verify,verify_ledger


class UniformFourTests(unittest.TestCase):
    def test_exact_exponent_optimization(self):
        opt=exponents(Q(2,5))
        self.assertEqual(opt["uniform4"],Q(7,5))
        for i in range(1,101):
            eta=Q(i,100)
            self.assertGreaterEqual(exponents(eta)["uniform4"],Q(7,5))
            if eta!=Q(2,5):
                self.assertGreater(exponents(eta)["uniform4"],Q(7,5))
        for r in range(1,257):
            d=floor_power(r)
            self.assertLessEqual(d**5,r**7)
            self.assertGreater((d+1)**5,r**7)
        for eta in (0,Q(0),Q(2),0.4):
            with self.assertRaises(ValueError):exponents(eta)

    def test_formal_ledger(self):
        for b in (1,2,3):
            self.assertTrue(verify_ledger(formal_ledger(b)))
        z=formal_ledger(2,Q(3,2),Q(1,5),Q(7,2),Q(1,11),3)
        self.assertTrue(verify_ledger(z))
        for key,value in (("low_remaining","1"),("high_owner_lower","0"),("r0","1"),("alpha","1")):
            bad=copy.deepcopy(z);bad[key]=value
            with self.assertRaises(ValueError):verify_ledger(bad)
        for params in ((Q(0),Q(1),1),(Q(1),Q(0),1),(Q(1),Q(1),0)):
            with self.assertRaises(ValueError):formal_ledger(1,Q(1),Q(1),*params)

    def test_real_cases_and_deletion_regression(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        self.assertFalse(c["container_theorem"])
        high=low=nontrivial=0
        for x in c["cases"]:
            self.assertEqual(verify(x),len(x["receipts"]))
            for z in x["receipts"]:
                if z["mode"]=="LOW":
                    low+=1
                    if z["hit_owners"]:nontrivial+=1
                else:high+=1
        self.assertGreaterEqual(high,9)
        self.assertGreaterEqual(low,9)
        self.assertGreater(nontrivial,0)

    def test_receipt_mutations(self):
        x=certificate()["cases"][0]
        for field,value in (("heavy_edges",-1),("hit_owners",[]),("mode","LOW")):
            y=copy.deepcopy(x);y["receipts"][0][field]=value
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][-1]["low"]["physical_degree"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][0]["high"]["eligible"]=[]
        with self.assertRaises(ValueError):verify(y)

    def test_strict_threshold_and_mask(self):
        x=certificate()["cases"][-1]
        z=split(x,1,1)
        self.assertEqual(z["mode"],"HIGH")
        self.assertTrue(set(z["high"]["eligible"])<=set(x["core"]))
        z=split(x,1000,1)
        self.assertEqual(z["mode"],"LOW")
        self.assertEqual(z["low"]["edges"],[e for k,e in x["edges"]])
        self.assertEqual(z["low"]["available"],x["available"])
        for h,L in ((0,1),(1,0),(True,1)):
            with self.assertRaises(ValueError):split(x,h,L)


if __name__=="__main__":
    unittest.main()
