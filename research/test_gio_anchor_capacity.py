import copy,os,unittest
from itertools import combinations,product
from gio_anchor_capacity import certificate,allocate,formal,floor_root12
from gio_anchor_capacity_verify import verify_allocation,verify_formal

P=os.getenv("GIO_ANCHOR_PARENT");D=os.getenv("GIO_ANCHOR_DENSE")

class AnchorCapacityTests(unittest.TestCase):
    def test_literal_profiles(self):
        c=certificate(P,D);rows=[z for x in c["cases"] for z in x["receipts"]]
        self.assertEqual(len(rows),116);self.assertEqual(sum(z["parent_count"] for z in rows),7199)
        v=[p for z in rows for p in z["profiles"]];a=[p["allocation"] for p in v]
        self.assertEqual(len(v),348);self.assertEqual(sum(p["good"] for p in v),20594)
        self.assertEqual(sum(p["support"] for p in a),16983)
        self.assertEqual(sum(p["total_capacity"] for p in a),19503)
        self.assertEqual(sum(len(p["selected"]) for p in a),11654)
        self.assertEqual(sum(p["dual_upper"] for p in a),19503)
        self.assertEqual(sum(len(p["saturated"]) for p in a),6382)
        self.assertEqual(sum(bool(p["selected"]) for p in a),264)
        self.assertEqual(sum(len(p["selected"])==p["total_capacity"] for p in a),180)
        self.assertFalse(c["global_all_regimes_proved"])

    def test_exhaustive_small_capacity(self):
        pool=[(0,1,2),(0,3,4),(1,3,5),(2,4,5),(0,2,5),(1,2,4)]
        for weights in product(range(3),repeat=len(pool)):
            groups={a:[tuple(sorted((*a,10+3*j,11+3*j,12+3*j))) for j in range(w)] for a,w in zip(pool,weights) if w}
            for cap in (1,2):
                z=allocate(groups,cap);verify_allocation(groups,z)
                best=0
                for x in product(*(range(w+1) for w in weights)):
                    if all(sum(k for a,k in zip(pool,x) if i in a)<=cap for i in range(6)):best=max(best,sum(x))
                self.assertLessEqual(len(z["selected"]),best)
                self.assertLessEqual(best,z["dual_upper"])
                self.assertLessEqual(z["dual_upper"],3*len(z["selected"]))

    def test_tight_approximation(self):
        # Greedy first triple saturates three independent anchors; each could
        # instead support a different disjoint triple. The factor 3 is tight.
        triples=[(0,1,2),(0,3,4),(1,5,6),(2,7,8)]
        g={a:[tuple(sorted((*a,10+3*j,11+3*j,12+3*j)))] for j,a in enumerate(triples)}
        z=allocate(g,1);self.assertEqual(verify_allocation(g,z),1)
        self.assertEqual(z["dual_upper"],3)
        self.assertEqual(len(set().union(*map(set,triples[1:]))),9)

    def test_projection_cap(self):
        g={(0,1,2):[(0,1,2,3,4,5),(0,1,2,6,7,8)],(0,3,4):[(0,3,4,6,7,8)]}
        z=allocate(g,3,1);self.assertEqual(len(z["selected"]),2)
        self.assertEqual(verify_allocation(g,z),2)
        for key in ("dual_upper","outside_capacity","support"):
            bad=copy.deepcopy(z);bad[key]+=1
            with self.assertRaises(ValueError):verify_allocation(g,bad)
        with self.assertRaises(ValueError):allocate(g,0)

    def test_root12(self):
        for k in (1,2,3,10,12345,10**20):
            self.assertEqual(floor_root12(k**12),k)
            self.assertEqual(floor_root12((k+1)**12-1),k)
        with self.assertRaises(ValueError):floor_root12(0)

    def test_formal(self):
        from fractions import Fraction as Q
        from gio_generalized_gq import balanced_ledger
        for z in certificate(P,D)["ledgers"]:self.assertTrue(verify_formal(z))
        z=formal(balanced_ledger(2,Q(3,2),Q(1,5)));self.assertTrue(verify_formal(z))
        for key,val in (("mass_coefficient","1"),("rank1_coefficient","1"),("u_power","1/5")):
            bad=copy.deepcopy(z);bad[key]=val
            with self.assertRaises(ValueError):verify_formal(bad)

if __name__=="__main__":unittest.main()
