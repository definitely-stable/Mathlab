"""Independent literal event and finite GF5 weight certificates."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6, source_first_bbo
from hyp105_aa4_branch_a_integrated_referee import gf5_nonzero_flows
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import certificate as incremental, Prefix, _vector
from frontier_c3_w38_progressive import frozen
from frontier_c3_geometric_mass import compile_native as compile_parent, classified_spectrum
from frontier_c3_exceptional_mass import (compile_native,event_census,profile,flow_table,motif_table,
    canonical_sign,signs,incidence_masks,components,zero_sum_count,audit_event_weights,classify_historical)
from test_frontier_c3_minimal_cover import rows, ROOT

P=palette()


def from_edges(p,l,m=6):
    S=[[] for _ in range(m)]
    for c,e in enumerate(p+l):
        for i in e:S[i].append(c)
    return tuple(map(tuple,S))


def literal_events(dim,S,I):
    n=len(I);V=[_vector(dim,s,P[j]) for s,j in zip(S,I)];anchor=set(S[-1])
    out=[]
    def total(ids):return tuple(sum(V[i][c] for i in ids)%5 for c in range(dim))
    for k in (2,3):
        right=[(b,total(b)) for b in combinations(range(n),k)]
        for a in combinations(range(n),k-1):
            x=total(a)
            for b,y in right:
                if set(a)&set(b) or any(x[c]!=y[c] for c in range(dim) if c not in anchor):continue
                p=tuple((y[c]-x[c])%5 for c in S[-1])
                if p in P:out.append((P.index(p),k,a,b))
    return tuple(sorted(out))


def literal_dp(S):
    """Independent coordinate-current DP, only small four-owner controls."""
    m=len(S);d=defaultdict(list)
    for i,s in enumerate(S):
        for c in s:d[c].append(i)
    states={(0,)*m:1}
    for ids in d.values():
        opts=[v for v in product(range(1,5),repeat=len(ids)) if sum(v)%5==0]
        nxt=defaultdict(int)
        for a,w in states.items():
            for v in opts:
                b=list(a)
                for i,x in zip(ids,v):b[i]=(b[i]+x)%5
                nxt[tuple(b)]+=w
        states=nxt
    return {s:states.get(tuple(4 if i in s else 1 for i in range(m)),0) for s in signs(m)}


def readable(d):
    return [{"key":str(k),"count":v} for k,v in sorted(d.items())]


class FrontierC3ExceptionalMass(unittest.TestCase):
    def test_degree_two_crosswalk_and_independent_flows(self):
        cyc=[(j,(j+1)%6) for j in range(6)]
        bx=[(1,2)]*2+[(0,3),(3,4),(4,5),(5,0)]
        by=[(0,1)]*2+[(2,3),(3,4),(4,5),(5,2)]
        for name,p,l,expected,classes in (
            ("D6",cyc,cyc,[5265,5454,5454,5265,5454,5643,5454,5454,5454,5265],
             {"E":48519,"HH":5643}),
            ("BBO",bx,by,[5175,5346,5436,5346,5436,5535,5436,5346,5436,5346],
             {"E":37431,"P":5436,"L":5436,"HH":5535})):
            q=motif_table(from_edges(p,l),6)
            self.assertEqual(list(q["counts"].values()),expected)
            self.assertEqual(q["counts"],{s:gf5_nonzero_flows(p+l,set(s)) for s in signs(6)})
            self.assertEqual(q["class_weights"],classes)
            self.assertEqual(q["affine_dimension"],7)
            print("CROSSWALK",name,json.dumps(dict(total=q["total"],classes=classes,
                  sign_classes=q["sign_classes"],defects=readable(q["defect_weights"]))),flush=True)

    def test_actual_historical_motifs(self):
        g=model("W32","correlated");available=set(range(len(g["flags"])))
        for label,table,expected in (("D6",source_first_d6(g,available),{"E":48519,"HH":5643}),
                                     ("HISTORICAL_BBO",source_first_bbo(g,available),
                                      {"E":37431,"P":5436,"L":5436,"HH":5535})):
            self.assertTrue(table)
            for ids in sorted(table)[:3]:
                S=tuple(tuple(g["f"][p])+tuple(c+g["aP"] for c in g["g"][l]) for p,l in
                        (g["flags"][i] for i in ids))
                self.assertEqual(classify_historical(g,ids),label)
                self.assertEqual(motif_table(S,g["aP"])["class_weights"],expected)

    def test_high_multiplicity_and_disconnected_controls(self):
        S=((0,1,4,5),(0,1,4,6),(0,2,4,5),(0,2,4,6))
        z=flow_table(S)
        self.assertFalse(z["degree_two"])
        self.assertEqual(z["counts"],literal_dp(S))
        self.assertGreater(z["counts"][(0,3)],0)
        self.assertEqual(z["coordinates"],6)
        self.assertEqual(z["affine_dimension"],7)
        for h in range(1,7):
            self.assertEqual(zero_sum_count(h),sum(sum(v)%5==0 for v in product(range(1,5),repeat=h)))
        # Two disconnected three-owner components, no singleton,
        # but each has odd size so no balanced signed checksum.
        A=((0,1,3,4),(1,2,4,5),(0,2,3,5))
        U=A+tuple(tuple(c+6 for c in s) for s in A)
        q=flow_table(U)
        self.assertEqual(q["components"],2)
        self.assertEqual(set(q["counts"].values()),{0})
        self.assertTrue(all(x.bit_count()==2 for x in incidence_masks(U)))
        singleton=((0,1,4,5),(0,1,4,6),(0,2,4,5),(2,3,6,7))
        self.assertEqual(set(flow_table(singleton)["counts"].values()),{0})

    def test_literal_event_controls_and_budget(self):
        rng=random.Random(938)
        cases=[(8,4,((0,1,4,5),(0,1,4,6),(0,2,4,5),(0,2,4,6))),
               (12,6,((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11)))]
        pool=[a+b for a in combinations(range(6),2) for b in combinations(range(6,12),2)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work,"classified")
            for dim,split,S in cases:
                j=P.index((1,1,1,1));I=(j,)*(len(S)-1);old=Prefix(dim)
                for i,s in enumerate(S[:-1]):self.assertTrue(old.append(i,s,P[j])["accepted"])
                q=event_census(exe,dim,split,S,I)
                self.assertEqual(q["events"],literal_events(dim,S,I))
                self.assertGreater(q["exact_mass"],0)
                self.assertEqual(q["classes"],classified_spectrum(ref,dim,split,S,I)["classes"])
                self.assertEqual(event_census(exe,dim,split,S,I,event_cap=q["exact_mass"])["events"],q["events"])
                for cap in (0,q["exact_mass"]-1):
                    u=event_census(exe,dim,split,S,I,event_cap=cap)
                    self.assertEqual(u["status"],"UNKNOWN");self.assertIsNone(u["events"])
                self.assertEqual(event_census(exe,dim,split,S,I,budget=0)["status"],"UNKNOWN")
                self.assertEqual(event_census(exe,dim,split,S[-1:],(),budget=0,event_cap=0)["exact_mass"],0)
            for _ in range(16):
                cand=rng.sample(pool,15);old=Prefix(12);S=[];I=[]
                for s in cand[:-1]:
                    j=rng.randrange(51)
                    if old.append(len(S),s,P[j])["accepted"]:S.append(s);I.append(j)
                S.append(cand[-1])
                q=event_census(exe,12,6,S,I)
                self.assertEqual(q["events"],literal_events(12,S,I))
                self.assertEqual(q["classes"],classified_spectrum(ref,12,6,S,I)["classes"])

    def test_genuine_exceptional_profiles(self):
        w32=json.loads((ROOT/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json").read_text())
        w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
        g,I=frozen()
        cases=[(model("W32","correlated"),44,w32["palette_indices"]),
               (model("W33","correlated"),79,w33["palette_indices"]),
               (model("W33","correlated"),159,w33["palette_indices"]),(g,425,I),(g,768,I)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);ref=compile_parent(work,"classified")
            for g,n,I in cases:
                dim,S=rows(g,n+1);I=I[:n];split=g["aP"]
                q=event_census(exe,dim,split,S,I);z=classified_spectrum(ref,dim,split,S,I)
                self.assertEqual(q["counts"],z["counts"])
                self.assertEqual(q["classes"],z["classes"])
                audit=audit_event_weights(g,S,split,q["events"])
                self.assertEqual(sum(audit["types"].values()),q["exact_mass"])
                print("EXCEPTION",g["kind"],n,json.dumps(dict(mass=q["exact_mass"],
                    coarse=readable(q["coarse"]),degree_two=readable(q["degree_two"]),
                    profiles=readable(q["profiles"]),types=readable(audit["types"]),
                    flow_weights=readable(audit["weights"]),coordinate_profiles=readable(audit["profiles"]),
                    work=q["charged_work"])),flush=True)


if __name__=="__main__":unittest.main()
