"""Independent C3-CSP finite falsifiers (no all-order feasibility)."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from random import Random
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6, source_first_bbo
from frontier_c3_conflict_palette import palette
from frontier_c3_csp import (P0,P1,actual_supports,magnitude_profiles,cycle_program,
    collision,compile_flat,in_flat,flat_probability,magnitude_flat,solve_flats,
    trade_census,solve_trades,actual_csp)


def signed_events(S,P):
    """Independent dense coordinate sum equality on fixed four/sixset."""
    n=len(S)
    C=sorted({c for s in S for c in s})
    rows=[dict(zip(s,p)) for s,p in zip(S,P)]
    return any(all(sum((1 if i in pos else -1)*row.get(c,0)
                       for i,row in enumerate(rows))%5==0 for c in C)
               for pos in combinations(range(n),n//2))


def dense_counts(S,P):
    C=sorted({c for s in S for c in s})
    rows=[dict(zip(s,p)) for s,p in zip(S,P)]
    out={2:0,3:0}
    for k in out:
        sums={e:tuple(sum(rows[i].get(c,0) for i in e)%5 for c in C)
              for e in combinations(range(len(S)),k)}
        for e,f in combinations(sums,2):
            out[k]+=int(not set(e)&set(f) and sums[e]==sums[f])
    return out


class FrontierC3CSP(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.examples={}
        for kind in ("W32","W33","Qminus24","dualQminus42"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            for name,rows in (("D6",source_first_d6(g,A)),("BBo",source_first_bbo(g,A))):
                if rows and name not in cls.examples:
                    cls.examples[name]=(g,min(rows))
            if len(cls.examples)==2:
                break

    def test_magnitude_profiles(self):
        z=magnitude_profiles()
        self.assertEqual(len(z),16)
        self.assertEqual(sum(map(len,z.values())),51)
        for m,rows in z.items():
            n=m.count(2)
            self.assertEqual(len(rows),{0:1,1:4,2:3,3:3,4:4}[n])
        self.assertIn(P0,z[(2,)*4])
        self.assertIn(P1,z[(2,)*4])

    def test_actual_cycle_circuits_and_ranks(self):
        self.assertEqual(set(self.examples),{"D6","BBo"})
        rng=Random(87)
        for name,(g,ids) in self.examples.items():
            S=actual_supports(g,ids)
            p=cycle_program(S)
            self.assertEqual((len(p["pairs"]),len(p["rows"]),p["components"]),(12,7,1))
            self.assertEqual(len(magnitude_flat(p)),12)
            D=((P0,P1),)*6
            f=compile_flat(p,D)
            self.assertEqual(len(f),5 if name=="D6" else 3)
            self.assertEqual(flat_probability(f),Q(1,32) if name=="D6" else Q(1,8))
            count=0
            for x in range(64):
                P=tuple(D[i][(x>>i)&1] for i in range(6))
                direct=signed_events(S,P)
                self.assertEqual(collision(p,P),direct)
                self.assertEqual(in_flat(f,x),direct)
                count+=direct
            self.assertEqual(count,2 if name=="D6" else 8)
            # Full 51-pattern check, including an actual known all-ones event.
            for P in [((1,1,1,1),)*6]+[tuple(rng.choice(palette()) for _ in range(6)) for _ in range(24)]:
                self.assertEqual(collision(p,P),signed_events(S,P))
            profiles=[v for v in magnitude_profiles().values() if len(v)>1]
            for j in range(5):
                D=tuple(tuple(rng.sample(rng.choice(profiles),2)) for _ in range(6))
                f=compile_flat(p,D)
                for x in range(64):
                    P=tuple(D[i][(x>>i)&1] for i in range(6))
                    self.assertEqual(in_flat(f,x),signed_events(S,P))

    def test_exhaustive_affine_search(self):
        rng=Random(35)
        for n in range(1,7):
            for _ in range(25):
                F=[tuple((rng.randrange(1<<n),rng.randrange(2))
                         for j in range(rng.randrange(1,4))) for i in range(rng.randrange(1,8))]
                good=[x for x in range(1<<n)
                      if all(not all((m&x).bit_count()%2==b for m,b in f) for f in F)]
                z=solve_flats(n,F,node_budget=1000)
                self.assertEqual(z["status"],"SAT" if good else "UNSAT")
                if good:
                    self.assertIn(z["bits"],good)
        self.assertEqual(solve_flats(1,[((1,0),),((1,1),)])["status"],"UNSAT")
        self.assertEqual(solve_flats(1,[((1,0),)],node_budget=1)["status"],"UNKNOWN")
        self.assertEqual(solve_flats(2,[()])["status"],"UNSAT")
        self.assertEqual(solve_flats(2,[None])["status"],"SAT")

    def test_independent_trade_census_and_lazy(self):
        for name,(g,ids) in self.examples.items():
            S=actual_supports(g,ids)
            allones=((1,1,1,1),)*6
            a=trade_census(S,allones)
            self.assertEqual(a["status"],"COMPLETE")
            self.assertEqual(a["counts"],dense_counts(S,allones))
            self.assertGreater(a["counts"][3],0)
            z=actual_csp(g,ids,seed_motifs=True,node_budget=2000,round_budget=40)
            self.assertEqual(z["status"],"SAT")
            self.assertEqual(z["original_ids"],ids)
            self.assertEqual(dense_counts(S,z["patterns"]),{2:0,3:0})
            self.assertEqual(z["census"]["counts"],{2:0,3:0})
            self.assertEqual(actual_csp(g,ids,max_subsets=0)["status"],"UNKNOWN")
            # Force no preseeded constraints; verifier remains authoritative.
            w=actual_csp(g,ids,seed_motifs=False,node_budget=2000,round_budget=40)
            self.assertEqual(w["status"],"SAT")
            self.assertEqual(dense_counts(S,w["patterns"]),{2:0,3:0})
        # Bounded union of literal original motifs, independently verified if SAT.
        g,ids=self.examples["D6"]
        A=set(range(len(g["flags"])))
        b=source_first_bbo(g,A)
        U=tuple(sorted(set(ids)|set(min(b)))) if b else ids
        z=actual_csp(g,U,node_budget=4000,round_budget=80)
        self.assertIn(z["status"],("SAT","UNSAT","UNKNOWN"))
        if z["status"]=="SAT":
            self.assertEqual(dense_counts(actual_supports(g,U),z["patterns"]),{2:0,3:0})

    def test_non_degree_two_oracle_and_nogood(self):
        # Distinct weight-four supports with a degree-four coordinate:
        # pair equality under all-one patterns, not a degree-two union.
        S=(((0,0),(0,1),(1,0),(1,1)),
           ((0,0),(0,2),(1,2),(1,3)),
           ((0,0),(0,1),(1,2),(1,3)),
           ((0,0),(0,2),(1,0),(1,1)))
        P=((1,1,1,1),)*4
        self.assertEqual(trade_census(S,P)["counts"],{2:1,3:0})
        self.assertEqual(trade_census(S,P,max_pairs=0)["status"],"UNKNOWN")
        with self.assertRaises(ValueError):
            cycle_program(S)
        # Identical marked first-slot patterns on all four owners realize a trade.
        D=((P0,P1),)*4
        self.assertGreater(trade_census(S,(P0,)*4)["counts"][2],0)
        x=solve_trades(S,D,node_budget=1000,round_budget=32)
        self.assertEqual(x["status"],"SAT")
        self.assertGreater(x["lazy"].get("singleton_nogood",0),0)
        self.assertEqual(dense_counts(S,x["patterns"]),{2:0,3:0})
        self.assertEqual(solve_trades(S,D,round_budget=1)["status"],"UNKNOWN")


if __name__=="__main__":
    unittest.main()
