import copy
import unittest
from fractions import Fraction as Q
from itertools import combinations
from gio_dense_neighborhood import certificate,exponents,formal_ledger,finish
from gio_dense_neighborhood_verify import verify,verify_ledger


class DenseNeighborhoodTests(unittest.TestCase):
    def test_exact_fixtures(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        self.assertEqual(sum(verify(x) for x in c["cases"]),45)
        modes={z["mode"] for x in c["cases"] for z in x["receipts"]}
        self.assertIn("DENSE_MASS",modes)
        self.assertIn("SPARSE_D6",modes)
        self.assertFalse(c["uniform_subquadratic_rank2"])

    def test_positive_dense_block(self):
        c=certificate()["synthetic_control"]
        self.assertEqual(verify(c),5)
        self.assertEqual(len(c["edges"]),96)
        for z in c["receipts"][:4]:
            self.assertEqual(z["mode"],"DENSE_MASS")
            self.assertEqual(z["blocks"][0]["m"],9)
            self.assertEqual(len(z["blocks"][0]["cycles"]),6)
            self.assertEqual(len(z["block_selected"]),3)

    def test_saturation_cover(self):
        pool=list(combinations(range(8),6))[:8]
        for mask in range(256):
            E=[e for i,e in enumerate(pool) if mask>>i&1]
            for cap in (1,2,3):
                for T in (1,2,4,8):
                    z=finish(8,E,cap,T);rec=z["extraction"]
                    if z["after_saturation"] is not None:
                        sat=set(rec["saturated"])
                        self.assertEqual(z["after_saturation"],[list(e) for e in E if not sat.intersection(e)])
                        self.assertLess(len(z["after_saturation"]),T)
                        self.assertLessEqual(len(sat)*cap,6*len(rec["selected"]))

    def test_ledger(self):
        for b in (1,2,3):self.assertTrue(verify_ledger(formal_ledger(b)))
        z=formal_ledger(2,Q(3,2),Q(1,5),Q(5),Q(1,7),3);self.assertTrue(verify_ledger(z))
        for k,v in (("r0_hex","0x1"),("r0_hex","0X"+z["r0_hex"][2:]),("small_total","0"),("alpha","1"),("kd","1")):
            with self.subTest(field=k,value_kind="threshold" if k=="r0_hex" else v):
                y=copy.deepcopy(z);y[k]=v
                with self.assertRaises(ValueError):verify_ledger(y)

    def test_exponents(self):
        z=exponents(Q(2,11),Q(2,11))
        self.assertEqual(z["uniform3"],Q(20,11));self.assertEqual(z["uniform4"],Q(19,11))
        for i in range(1,40):
            for j in range(1,40):
                eta,eps=Q(i,100),Q(j,100)
                if 5*eps+6*eta<=2:self.assertGreaterEqual(exponents(eta,eps)["uniform3"],Q(20,11))
        with self.assertRaises(ValueError):exponents(Q(2,5),Q(1,10))

    def test_mutations(self):
        c=certificate()["cases"][0]
        for k,v in (("removed",[]),("remaining_pmax",-1),("budget",0)):
            y=copy.deepcopy(c);y["receipts"][0][k]=v
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(c);y["receipts"][0]["blocks"][0]["p"]+=1
        with self.assertRaises(ValueError):verify(y)


if __name__=="__main__":unittest.main()
