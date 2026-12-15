import copy,os,unittest
from gio_role_separated_low import certificate,fifth_root,ledger
from gio_role_separated_low_verify import verify_ledger

S=os.getenv("GIO_ROLE_SAT");P=os.getenv("GIO_ROLE_PARENT");D=os.getenv("GIO_ROLE_DENSE")

class RoleSeparatedTests(unittest.TestCase):
    def test_literal_profiles(self):
        c=certificate(S,P,D);rows=[z for x in c["cases"] for z in x["receipts"]]
        self.assertEqual(len(c["cases"]),29);self.assertEqual(len(rows),116)
        self.assertEqual(sum(len(z["W"]) for z in rows),1495)
        self.assertEqual(sum(len(z["relaxed"]) for z in rows),7199)
        self.assertEqual(sum(len(z["strict"]) for z in rows),4512)
        self.assertEqual(sum(len(z["gain"]) for z in rows),2687)
        self.assertEqual(sum(bool(z["gain"]) for z in rows),40)
        self.assertEqual(sum(sum(n for i,n in z["suppressed_anchor_loads"]) for z in rows),3405)
        self.assertEqual(sum(len(z["after_true_deletion"]) for z in rows),7081)
        self.assertEqual(sum(len(z["relaxed"])-len(z["after_true_deletion"]) for z in rows),118)
        sub=[z for z in rows if z["status"]=="MAXIMAL_SHORTFALL"]
        self.assertEqual(len(sub),49)
        self.assertEqual(sum(len(z["relaxed"]) for z in sub),5700)
        self.assertEqual(sum(len(z["strict"]) for z in sub),3061)
        self.assertEqual(sum(bool(z["gain"]) for z in sub),39)
        self.assertFalse(c["rank1_quadratic_proved"])

    def test_fifth_root(self):
        for r in range(1,4097):
            u=fifth_root(r);self.assertLessEqual(u**5,r);self.assertLess(r,(u+1)**5)
        for u in (10,100,10**20):
            self.assertEqual(fifth_root(u**5),u)
            self.assertEqual(fifth_root(u**5-1),u-1)

    def test_uniform_ledger(self):
        from fractions import Fraction as Q
        from gio_generalized_gq import balanced_ledger
        c=certificate(S,P,D);self.assertEqual(len(c["ledgers"]),9)
        for z in c["ledgers"]:self.assertTrue(verify_ledger(z))
        z=ledger(balanced_ledger(2,Q(3,2),Q(1,5)),12345)
        self.assertTrue(verify_ledger(z))
        for k,v in (("Lambda_unit","1"),("ell",0),("r0_coefficient_hex","0x1"),
                    ("true_predelete_coefficient","1"),("rank2_coefficient","1")):
            q=copy.deepcopy(z);q[k]=v
            with self.assertRaises(ValueError):verify_ledger(q)

    def test_roles_not_true_deletion(self):
        rows=[z for x in certificate(S,P,D)["cases"] for z in x["receipts"]]
        for z in rows:
            B=set(map(tuple,z["relaxed"]));Q=set(map(tuple,z["strict"]));G=set(map(tuple,z["gain"]))
            self.assertEqual(B,Q|G);self.assertFalse(Q&G)
            self.assertEqual(set(map(tuple,z["after_true_deletion"])),{e for e in B if z["true_deletion"] not in e})
            self.assertEqual(Q,{e for e in B if not set(z["W"]).intersection(e)})

if __name__=="__main__":unittest.main()
