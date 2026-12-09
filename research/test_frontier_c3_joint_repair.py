"""Independent dense exhaustive joint assignments, not deletion-only checks."""
from itertools import combinations, product
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_joint_repair import (joint, qualified, supersets, geo, NONMINIMAL,
                                      NONMINIMAL_OLD, DOUBLE_D6, compile_native, compile_full)

P=palette()


def dense(d,S,A):
    X=[_vector(d,s,P[j]) for s,j in zip(S,A)]
    for k in (1,2,3):
        seen=set()
        for ids in combinations(range(len(A)),k):
            x=tuple(sum(X[i][c] for i in ids)%5 for c in range(d))
            if x in seen:
                return False
            seen.add(x)
    return True


def brute(d,S,I,p,M,domains,r):
    assert dense(d,S[:-1],I)
    for k in range(min(r,len(M))+1):
        for D in combinations(sorted(M),k):
            values=[domains.get(v,tuple(j for j in range(51) if j!=I[v])) for v in D]
            for V in product(*values):
                A=list(I)+( [p] )
                for v,j in zip(D,V): A[v]=j
                if dense(d,S,A):
                    return k
    return None


class FrontierC3JointRepair(unittest.TestCase):
    def test_double_d6_exact_minimum_and_full_output(self):
        I=(0,)*10
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            q=qualified(exe,oracle,geo(DOUBLE_D6,20),I,0,work,radius=1)
            self.assertEqual((q["status"],q["minimum_radius"]),("NO_REPAIR",None))
            z=qualified(exe,oracle,geo(DOUBLE_D6,20),I,0,work,radius=2)
            self.assertEqual((z["status"],z["minimum_radius"]),("VERIFIED_REPAIR",2))
            self.assertEqual(z["checked"],(11,55,165))
            self.assertTrue(dense(20,DOUBLE_D6,z["indices"]))
            self.assertEqual(brute(20,DOUBLE_D6,I,0,(0,5),{0:(1,),5:(1,)},2),2)
            a=qualified(exe,oracle,geo(DOUBLE_D6,20),I,0,work,
                        radius=2,mutable=(0,5),domains={0:(1,),5:(1,)})
            self.assertEqual(a["indices"],(1,0,0,0,0,1,0,0,0,0,0))

    def test_nonminimal_superset_is_necessary_in_restricted_domain(self):
        S=NONMINIMAL;I=NONMINIMAL_OLD;M=(0,3);V={0:(1,),3:(1,)}
        self.assertTrue(dense(12,S[:-1],I))
        self.assertFalse(dense(12,S,I+(0,)))
        self.assertFalse(dense(12,S,(1,0,0,0,0,36,0)))
        self.assertTrue(dense(12,S,(1,0,0,1,0,36,0)))
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_full(work)
            for radius in (0,1,2):
                expected=brute(12,S,I,0,M,V,radius)
                z=qualified(exe,oracle,geo(S,12),I,0,work,mutable=M,domains=V,radius=radius)
                self.assertEqual(z["minimum_radius"],expected)
                self.assertEqual(z["status"],"VERIFIED_REPAIR" if expected is not None else "NO_REPAIR")
                if radius==2:
                    self.assertEqual(z["transversal"]["minimal_sets"],((0,),))
                    self.assertEqual((z["changed"],z["sets_examined"]),((0,3),2))
                    self.assertEqual(z["indices"],(1,0,0,1,0,36,0))
                    self.assertEqual(z["checked"],(7,21,35))

    def test_superset_dedup_and_empty_or_locked(self):
        self.assertEqual(tuple(supersets(((0,),(1,)),range(4),2)),
                         ((0,),(1,),(0,1),(0,2),(0,3),(1,2),(1,3)))
        S=NONMINIMAL;I=NONMINIMAL_OLD
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for M,V in [((),{}),((0,3),{0:(),3:(1,)}),((0,),{0:(1,)})]:
                for p in (0,1,50):
                    for radius in (0,1,2):
                        expected=brute(12,S,I,p,M,V,radius)
                        z=joint(exe,12,S,I,p,mutable=M,domains=V,radius=radius)
                        self.assertEqual(z["minimum_radius"],expected)
                        self.assertEqual(z["status"],"CONDITIONAL_FOUND" if expected is not None else "NO_REPAIR")
            p=next(j for j in range(51) if dense(12,S,I+(j,)))
            z=joint(exe,12,S,I,p,mutable=(),radius=2)
            self.assertEqual((z["status"],z["minimum_radius"],z["changed"]),("CONDITIONAL_FOUND",0,()))

    def test_caps_and_invalid_domains(self):
        S=NONMINIMAL;I=NONMINIMAL_OLD;opts=dict(mutable=(0,3),domains={0:(1,),3:(1,)})
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for kw,reason in [({"max_calls":0},"TRANSVERSAL_CALL_CAP"),
                              ({"max_sets":0},"SET_CAP"),({"max_sets":1},"SET_CAP"),
                              ({"budget":0},"TRANSVERSAL_ORACLE_BUDGET")]:
                z=joint(exe,12,S,I,0,**opts,**kw)
                self.assertEqual((z["status"],z["reason"],z["minimum_radius"],z["indices"]),
                                 ("UNKNOWN",reason,None,None))
            q=joint(exe,12,S,I,0,**opts)
            z=joint(exe,12,S,I,0,**opts,max_calls=q["calls"]-1)
            self.assertEqual((z["status"],z["reason"]),("UNKNOWN","CALL_CAP"))
            with patch("frontier_c3_joint_repair.spectrum",side_effect=subprocess.TimeoutExpired("spectrum",1)):
                z=joint(exe,12,S,I,0,**opts)
                self.assertEqual((z["status"],z["reason"]),("UNKNOWN","TIMEOUT"))
            for V in ({0:(0,)},{0:(1,1)},{1:(1,)},{0:(51,)}):
                with self.assertRaises(ValueError):
                    joint(exe,12,S,I,0,mutable=(0,3),domains=V)
            with self.assertRaises(ValueError):
                joint(exe,12,S,I,0,radius=3)


if __name__=="__main__":
    unittest.main()
