"""Independent dense oracle and differential #892 comparisons."""
from itertools import combinations, product
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_joint_repair import joint, NONMINIMAL, NONMINIMAL_OLD, DOUBLE_D6, geo
from frontier_c3_directed_repair import directed, qualified, triple_d6, compile_native, compile_full

P=palette()


def dense(d,S,A):
    X=[_vector(d,s,P[j]) for s,j in zip(S,A)]
    for k in (1,2,3):
        seen=set()
        for ids in combinations(range(len(A)),k):
            key=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if key in seen: return False
            seen.add(key)
    return True


def brute(d,S,I,p,M,V,r):
    assert dense(d,S[:-1],I)
    for k in range(min(r,len(M))+1):
        for D in combinations(sorted(M),k):
            for values in product(*(V[v] for v in D)):
                A=list(I)+[p]
                for v,j in zip(D,values): A[v]=j
                if dense(d,S,A): return k
    return None


class FrontierC3DirectedRepair(unittest.TestCase):
    def test_induced_conflict_nonminimal_and_differential(self):
        S=NONMINIMAL;I=NONMINIMAL_OLD;M=(0,3);V={0:(1,),3:(1,)}
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            for radius in (0,1,2):
                z=qualified(exe,oracle,geo(S,12),I,0,work,mutable=M,domains=V,radius=radius)
                q=joint(exe,12,S,I,0,mutable=M,domains=V,radius=radius)
                expected=brute(12,S,I,0,M,V,radius)
                self.assertEqual(z["minimum_radius"],expected)
                self.assertEqual(z["minimum_radius"],q["minimum_radius"])
                self.assertEqual(z["status"],"VERIFIED_REPAIR" if expected is not None else "NO_REPAIR")
                if radius==2:
                    self.assertEqual(z["changed"],(0,3))
                    self.assertEqual(z["checked"],(7,21,35))
                    self.assertTrue(dense(12,S,z["indices"]))
                    # An induced old-only collision, not a witness of the new column.
                    rows=[x for x in z["ledger"] if x.get("changes")==((0,1),) and x["status"]=="FORBIDDEN"]
                    self.assertTrue(rows)
                    self.assertTrue(all(x["branch"]==(3,) and 6 not in sum(x["witness"],()) for x in rows))
                    self.assertEqual(z["exhausted_radii"],(0,1))

    def test_double_and_triple_exact_radius(self):
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            for S,d,M,r in ((DOUBLE_D6,20,(0,5),2),(triple_d6(),28,(0,5,10),3)):
                I=(0,)*(len(S)-1); V={v:(1,) for v in M}
                for radius in range(r+1):
                    z=qualified(exe,oracle,geo(S,d),I,0,work,mutable=M,domains=V,radius=radius)
                    expected=brute(d,S,I,0,M,V,radius)
                    self.assertEqual(z["minimum_radius"],expected)
                    self.assertEqual(z["status"],"VERIFIED_REPAIR" if expected is not None else "NO_REPAIR")
                    self.assertLessEqual(z["calls"],(radius+1)*z["nodes"])
                    if expected is not None:
                        self.assertEqual(z["changed"],M)
                        self.assertEqual(z["lower_bound"],r)
                        self.assertTrue(dense(d,S,z["indices"]))

    def test_restricted_domains_dense_and_joint_agreement(self):
        S=NONMINIMAL;I=NONMINIMAL_OLD
        cases=[((),{}),((0,),{0:(1,2)}),((0,3),{0:(1,2),3:(1,2)}),
               ((0,3),{0:(),3:(1,)}),((1,2,5),{1:(1,),2:(1,2),5:(0,1)})]
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for M,V in cases:
                for p in (0,1,50):
                    for radius in (0,1,2):
                        z=directed(exe,12,S,I,p,mutable=M,domains=V,radius=radius)
                        q=joint(exe,12,S,I,p,mutable=M,domains=V,radius=radius)
                        expected=brute(12,S,I,p,M,V,radius)
                        self.assertEqual(z["minimum_radius"],expected)
                        self.assertEqual(q["minimum_radius"],expected)
                        self.assertEqual(z["status"],"CONDITIONAL_FOUND" if expected is not None else "NO_REPAIR")
                        if expected is not None:
                            self.assertTrue(dense(12,S,z["indices"]))
                        else:
                            self.assertEqual(z["lower_bound"],radius+1)

    def test_caps_locked_and_validation(self):
        S=NONMINIMAL;I=NONMINIMAL_OLD;opts=dict(mutable=(0,3),domains={0:(1,),3:(1,)})
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            for kw,reason in [({"max_nodes":0},"NODE_CAP"),({"max_calls":0},"CALL_CAP"),
                              ({"budget":0},"ORACLE_BUDGET"),({"max_nodes":1},"NODE_CAP")]:
                z=directed(exe,12,S,I,0,**opts,**kw)
                self.assertEqual((z["status"],z["reason"],z["indices"],z["minimum_radius"]),
                                 ("UNKNOWN",reason,None,None))
            z=directed(exe,12,S,I,0,mutable=(3,),domains={3:(1,)},radius=3)
            self.assertEqual(z["status"],"NO_REPAIR")
            self.assertTrue(all(not x["branch"] for x in z["ledger"]))
            with patch("frontier_c3_directed_repair.spectrum",side_effect=subprocess.TimeoutExpired("spectrum",1)):
                z=directed(exe,12,S,I,0,**opts)
                self.assertEqual((z["status"],z["reason"]),("UNKNOWN","TIMEOUT"))
            with self.assertRaises(ValueError):
                directed(exe,12,S,I,0,mutable=(0,),domains={0:(0,)})
            with self.assertRaises(ValueError):
                directed(exe,12,S,I,0,radius=4)
            # Old assignment already contains a rectangle collision.
            rect=((0,1,4,5),(2,3,6,7),(0,1,6,7),(2,3,4,5),(8,9,10,11))
            with self.assertRaises(ArithmeticError):
                qualified(exe,oracle,geo(rect,12),(0,)*4,0,work)


if __name__=="__main__":
    unittest.main()
