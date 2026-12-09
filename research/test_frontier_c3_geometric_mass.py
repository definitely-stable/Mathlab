"""Dense classified oracle, independent saturated matching census and geometry controls."""
from itertools import combinations
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental, Prefix, _vector
from frontier_c3_w38_progressive import frozen
from frontier_c3_forbidden_spectrum import compile_native as compile_reference, spectrum as reference
from frontier_c3_sparse_cover_cost import compile_native as compile_marginal, census as marginal
from frontier_c3_geometric_mass import (compile_native, partition_census, classified_spectrum,
                                       source_girth8, reconcile, saturation)
from test_frontier_c3_minimal_cover import rows, ROOT

P=palette()


def dense(dim,split,S,I):
    """Literal all subset sums, exact raw and disjoint classes (small only)."""
    C=[_vector(dim,s,P[j]) for s,j in zip(S,I)];n=len(C);anchor=set(S[-1])
    out=[[[0]*4 for _ in range(2)] for j in P];raw=[[0,0] for j in P]
    def total(ids):return tuple(sum(C[i][c] for i in ids)%5 for c in range(dim))
    for k in (2,3):
        R=[(ids,total(ids)) for ids in combinations(range(n),k)]
        for a in combinations(range(n),k-1):
            t=saturation([S[i] for i in a]+[S[-1]],split);x=total(a)
            for b,y in R:
                p=tuple((y[c]-x[c])%5 for c in S[-1])
                if p not in P or any(x[c]!=y[c] for c in range(dim) if c not in anchor):continue
                j=P.index(p)
                if t==3:raw[j][k-2]+=1
                if not set(a)&set(b):out[j][k-2][t]+=1
    return tuple(tuple(tuple(v) for v in x) for x in out),raw


def qualify(test,exe,cls,dim,split,S,I,small=True):
    q=partition_census(exe,dim,split,S,I)
    z=classified_spectrum(cls,dim,split,S,I)
    g=source_girth8(S);a=reconcile(q,z,g)
    test.assertEqual(a["status"],"COMPLETE")
    if small:
        classes,raw=dense(dim,split,S,I)
        test.assertEqual(z["classes"],classes)
        test.assertEqual(tuple((x[0],x[2]) for x in q["patterns"]),tuple(map(tuple,raw)))
    return q,z,a


class FrontierC3GeometricMass(unittest.TestCase):
    def test_saturated_and_exceptional_controls(self):
        # Each is an actual 2v2 all-ones witness, with saturation E,L,P,HH.
        fixtures=[
            (8,4,((0,1,4,5),(0,1,4,6),(0,2,4,5),(0,2,4,6)),0),
            (8,4,((0,1,4,5),(0,1,4,6),(0,2,5,7),(0,2,6,7)),2),
            (8,4,((0,1,4,5),(0,2,4,5),(1,3,4,6),(2,3,4,6)),1),
            (12,6,((0,1,6,7),(0,2,6,8),(1,3,7,9),(4,5,10,11),(2,3,8,9)),3),
        ]
        j=P.index((1,1,1,1))
        with TemporaryDirectory() as work:
            exe=compile_native(work);cls=compile_native(work,"classified")
            for dim,split,S,t in fixtures:
                old=Prefix(dim);I=(j,)*(len(S)-1)
                for i,s in enumerate(S[:-1]):self.assertTrue(old.append(i,s,P[j])["accepted"])
                q,z,a=qualify(self,exe,cls,dim,split,S,I)
                self.assertGreater(z["classes"][j][0][t],0)
                if t==3:
                    self.assertGreater(q["patterns"][j][4],0)
                    self.assertEqual(q["patterns"][j][2]-q["patterns"][j][3],q["patterns"][j][4])
            S=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
            I=(j,)*5;old=Prefix(12)
            for i,s in enumerate(S[:-1]):self.assertTrue(old.append(i,s,P[j])["accepted"])
            q,z,a=qualify(self,exe,cls,12,6,S,I)
            self.assertGreater(z["classes"][j][1][3],0)
            self.assertEqual(source_girth8(S)["status"],"GIRTH_AT_LEAST_8")
            self.assertEqual(partition_census(exe,12,6,S,I,left_cap=0)["status"],"UNKNOWN")
            self.assertEqual(partition_census(exe,12,6,S,I,work_cap=0)["status"],"UNKNOWN")
            self.assertEqual(classified_spectrum(cls,12,6,S,I,budget=0)["status"],"UNKNOWN")
            self.assertEqual(partition_census(exe,12,6,S,I,work_cap=q["charged_work"])["patterns"],q["patterns"])
            self.assertEqual(partition_census(exe,12,6,S,I,work_cap=q["charged_work"]-1)["status"],"UNKNOWN")
            self.assertEqual(reconcile(dict(status="UNKNOWN"),z)["status"],"UNKNOWN")
            self.assertEqual(partition_census(exe,12,6,S[-1:],(),left_cap=0,work_cap=0)["orders"][3]["exact"],0)

    def test_girth_falsifier_and_random_dense(self):
        # A complete 3x3 incidence graph violates no-C4/no-C6; the
        # universal partition engine is still exact without that premise.
        p=((0,1),(2,3),(4,5));l=((6,7),(8,9),(10,11))
        self.assertEqual(source_girth8(tuple(a+b for a in p for b in l))["status"],"CYCLE")
        self.assertEqual(source_girth8(((0,1,6,7),(0,1,8,9),(2,3,8,9)),path_cap=0)["status"],"UNKNOWN")
        rng=random.Random(931)
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);cls=compile_native(work,"classified")
            for _ in range(16):
                cand=rng.sample(pool,13);old=Prefix(12);S=[];I=[]
                for s in cand[:-1]:
                    j=rng.randrange(51)
                    if old.append(len(S),s,P[j])["accepted"]:S.append(s);I.append(j)
                S.append(cand[-1]);qualify(self,exe,cls,12,6,S,I)

    def test_genuine_mass(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"]),
               (model("W33","correlated"),79,w33["palette_indices"]),
               (model("W33","correlated"),159,w33["palette_indices"]),(g,425,I),(g,768,I)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);cls=compile_native(work,"classified")
            ref=compile_reference(work);marg=compile_marginal(work)
            for g,n,I in cases:
                dim,S=rows(g,n+1);I=I[:n];split=g["aP"]
                q,z,a=qualify(self,exe,cls,dim,split,S,I,False)
                self.assertEqual(source_girth8(S)["status"],"GIRTH_AT_LEAST_8")
                v=reference(ref,dim,S,I,budget=2_000_000_000)
                w=marginal(marg,dim,split,S,I)
                self.assertEqual(z["counts"],v["counts"])
                self.assertEqual(a["exact_mass"],w["exact_mass"])
                self.assertEqual(a["actual_allowed"],len(v["allowed"]))
                self.assertEqual(q["orders"][3]["left"]["HH"],w["double_high"]
                                 if w["projection_keys"]==w["universe_subsets"][1]
                                 else q["orders"][3]["left"]["HH"])
                self.assertGreaterEqual(a["upper"],a["exact_mass"])
                print("MASS",g["kind"],n,json.dumps(dict(a,partition_work=q["charged_work"],
                      classification_work=z["charged_work"],overlap=sum(x[4] for x in q["patterns"]))),flush=True)


if __name__=="__main__":unittest.main()
