"""Independent literal checks of projection/reflection and weighted energy."""
from collections import Counter
from itertools import combinations, product
from fractions import Fraction
import unittest

from frontier_c1_energy import gq_columns, energy_ledger
from frontier_c1_local import weighted_energy, checksum_lift_certificate, projection_trade_ledger, star_classes
from gio_generalized_gq import model


def literal(named, keep, k):
    ids=sorted(named)
    m=len(named[ids[0]])
    sides=list(combinations(ids,k))
    def total(s):
        return tuple(sum(named[i][j] for i in s)%5 for j in range(m))
    totals=[total(s) for s in sides]
    true=projected=0
    for i,j in combinations(range(len(sides)),2):
        if set(sides[i]) & set(sides[j]):
            continue
        true += totals[i]==totals[j]
        projected += all(totals[i][p]==totals[j][p] for p in keep)
    return true,projected


def direct_energy(values):
    rows=Counter(tuple((x+y)%5 for x,y in zip(a,b))
                 for a,b in product(values,repeat=2))
    return sum(x*x for x in rows.values())


class FrontierC1Local(unittest.TestCase):
    def assert_ledger(self,named,keep,k):
        x=projection_trade_ledger(named.items(),keep,k)
        true,projected=literal(named,keep,k)
        self.assertEqual((x["original"],x["projected"]),(true,projected))
        self.assertEqual(x["false_projected"],projected-true)
        if x["lift"]["reflection_certified"]:
            self.assertEqual(true,projected)
        values=[tuple(v[j] for j in keep) for v in named.values()]
        self.assertEqual(x["energy"]["E2"],direct_energy(values))
        self.assertLessEqual(x["energy"]["E2"],x["energy"]["E2_weighted_bound"])
        self.assertLessEqual(x["energy"]["E2_weighted_bound"],x["energy"]["E2_uniform_bound"])
        return x

    def test_all_small_masks_and_projection_masks(self):
        points=((0,0,4),(0,1,3),(1,0,3),(1,1,2),(2,1,1),(2,2,0))
        for mask in range(1,64):
            named={2*i+7:v for i,v in enumerate(points) if mask>>i&1}
            for p in range(8):
                keep=tuple(i for i in range(3) if p>>i&1)
                for k in (2,3):
                    self.assert_ledger(named,keep,k)
                if len(keep)==2:
                    self.assertTrue(checksum_lift_certificate(named.items(),keep)["reflection_certified"])

    def test_injective_projection_does_not_reflect(self):
        edges=((0,1),(2,3),(0,2),(1,3))
        named={10+i:tuple(int(j in edge or j in (4+2*i,5+2*i))
                            for j in range(12))
               for i,edge in enumerate(edges)}
        x=self.assert_ledger(named,tuple(range(4)),2)
        self.assertEqual((x["original"],x["projected"],x["false_projected"]),(0,1,1))
        self.assertEqual(x["energy"]["M"],4)
        self.assertTrue(all(sum(v)==4 for v in named.values()))
        self.assertIsNotNone(x["false_example"])
        self.assertFalse(x["lift"]["reflection_certified"])

    def test_duplicate_images_and_zero_dimension(self):
        w=weighted_energy({():6})
        self.assertEqual((w["N"],w["M"],w["E2"],w["E2_weighted_bound"]),(6,1,1296,1296))
        self.assertEqual(w["normalized_indexed_E2"],6)
        weights={(0,):3,(1,):2,(2,):1}
        w=weighted_energy(weights)
        expanded=[v for v,mu in weights.items() for _ in range(mu)]
        self.assertEqual(w["E2"],direct_energy(expanded))
        self.assertEqual(w["l2_sq"],14)
        self.assertLessEqual(w["E2"],w["E2_weighted_bound"])
        self.assertGreaterEqual(w["distinct_image_K"],w["distinct_image_K_lower"])

    def test_weighted_hypercontractive_and_distinct_bounds(self):
        for d in (1,2):
            points=list(product(range(5),repeat=d))
            for w in (0,1,2):
                a=[v for v in points if sum(x!=0 for x in v)<=w]
                z=weighted_energy(dict.fromkeys(a,1))
                self.assertEqual(z["E2"],energy_ledger(a,triples=False)["E2"])
                self.assertLessEqual(z["E2"],16**w*len(a)**2)
                self.assertGreaterEqual(z["distinct_image_K"],Fraction(len(a),16**w))
        # Unbounded coordinate load: all columns share a coordinate.
        star=[tuple(int(i==0 or i==j) for i in range(32)) for j in range(1,32)]
        z=weighted_energy(dict.fromkeys(star,1))
        self.assertEqual(z["E2"],2*len(star)**2-len(star))
        self.assertLessEqual(z["E2"],256*len(star)**2)

    def test_genuine_stars_both_types(self):
        for name in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(name,"correlated")
            for scheme in ("constant","dependent"):
                columns=gq_columns(g,scheme)
                for side,labels in (("point",g["f"]),("line",g["g"])):
                    for owner in (0,len(labels)//2,len(labels)-1):
                        keep,groups=star_classes(g,columns,side,owner)
                        full=dict(pair for group in groups.values() for pair in group)
                        expected={i for i,flag in enumerate(g["flags"])
                                  if flag[0 if side=="point" else 1]==owner}
                        self.assertEqual(set(full),expected)
                        self.assertLessEqual(len(groups),4)
                        for k in (2,3):
                            x=self.assert_ledger(full,keep,k)
                            self.assertEqual(x["energy"]["M"],len(full))
                            self.assertEqual(x["energy"]["w"],2)
                            for group in groups.values():
                                y=self.assert_ledger(dict(group),keep,k)
                                self.assertTrue(y["lift"]["reflection_certified"])
                                self.assertEqual(y["false_projected"],0)
                                self.assertEqual(y["energy"]["M"],len(group))
        # Original IDs are not compacted to local 0..n-1 labels.

    def test_fail_closed(self):
        for weights in ({},{(1,):0},{(1,):-1},{(5,):1},{(True,):1},{(1,):True},{(1,):1,(1,2):2}):
            with self.assertRaises(ValueError):
                weighted_energy(weights)
        for named,keep,k in (
            ([(0,(1,)),(0,(2,))],(0,),2),
            ([(0,(1,)),(1,(1,))],(0,),2),
            ([(0,(1,))],(1,),2),
            ([(0,(1,))],(0,0),2),
            ([(0,(1,))],(0,),True),
        ):
            with self.assertRaises(ValueError):
                projection_trade_ledger(named,keep,k)


if __name__=="__main__":
    unittest.main()
