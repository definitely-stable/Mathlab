"""C3-magnitude independent finite certificates, no asymptotic inference."""
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from pathlib import Path
import unittest

from gio_generalized_gq import model
from gio_resilience import source_first_d6, source_first_bbo
from frontier_c3_conflict_palette import palette
from frontier_c3_csp import trade_census, actual_supports
from frontier_c3_magnitude import (MAGNITUDE_PAIR,LINE_SWAP_PAIR,BudgetExceeded,mask_classes,
    source_supports,candidate_census,magnitude_plan,actual_trades,sign_repair,
    affine_event,binary_domains,compile_binary,binary_derandomize,binary_sat)

CERT=Path(__file__).resolve().parents[1]/"docs/research/catalog/frontier-2026-c3-magnitude-w32.json"


def literal_trades(S,x):
    """Independent parent sparse oracle, literal counts on the same IDs."""
    V=tuple(sorted(S))
    z=trade_census(tuple(S[i] for i in V),tuple(x[i] for i in V))
    if z["status"]!="COMPLETE":
        raise AssertionError("independent oracle did not complete")
    return z["counts"]


def literal_event(S,D,E,bits):
    I=tuple(sorted(E[0]+E[1]))
    x=dict(zip(I,bits))
    z=Counter()
    for i in I:
        for c,v in zip(S[i],D[i][x[i]]):
            z[c]+=v if i in E[0] else -v
    return all(v%5==0 for v in z.values())


class FrontierC3Magnitude(unittest.TestCase):
    def test_all_masks(self):
        P=mask_classes()
        self.assertEqual(len(P),16)
        self.assertEqual(sum(map(len,P.values())),51)
        for mask in product(range(2),repeat=4):
            expected=tuple(a for a in product(range(1,5),repeat=4)
                           if sum(a)%5==4 and tuple(int(x in (2,3)) for x in a)==mask)
            self.assertEqual(P[mask],expected)
            self.assertEqual(len(expected),(1,4,3,3,4)[sum(mask)])

    def test_full_w32_magnitude_and_witness(self):
        c=json.loads(CERT.read_text(encoding="utf-8"))
        g=model("W32","correlated")
        S=source_supports(g)
        self.assertEqual((len(S),g["aP"],g["aL"]),(45,6,6))
        z=candidate_census(S)
        self.assertEqual(z["hist"],{int(k):{int(j):n for j,n in v.items()}
                                   for k,v in c["structural_hist"].items()})
        self.assertEqual(len(z["rows"]),244+111159)
        m=magnitude_plan(S,z)
        self.assertEqual(m["initial_upper"],Q(c["magnitude"]["initial_upper"]))
        self.assertEqual(m["final_upper"],c["magnitude"]["final_upper"])
        self.assertEqual(m["unresolved_counts"],{int(k):v for k,v in c["magnitude"]["unresolved_counts"].items()})
        self.assertEqual(["".join(map(str,m["masks"][i])) for i in S],c["magnitude"]["masks"])
        self.assertEqual(actual_trades(S,m["assignment"]),{2:(),3:(((4,22,25),(6,8,39)),)})
        self.assertEqual(literal_trades(S,m["assignment"]),{2:0,3:1})
        self.assertEqual(len(c["palette_indices"]),len(S))
        x={i:palette()[j] for i,j in zip(S,c["palette_indices"])}
        self.assertEqual(literal_trades(S,x),{2:0,3:0})
        self.assertEqual(actual_trades(S,x),{2:(),3:()})
        y=sign_repair(S,m["assignment"],max_trials=64)
        self.assertEqual(y["status"],"ZERO_TRADES")
        self.assertEqual(y["changes"],((4,(1,2,2,4),(4,2,2,1)),))
        self.assertEqual(y["assignment"],x)
        self.assertEqual(y["after"],{2:(),3:()})
        # Independent direct check of every subset sum of order 0..3.
        C=tuple(sorted({v for a in S.values() for v in a}))
        self.assertEqual(len(C),12)
        vectors={i:tuple(dict(zip(S[i],x[i])).get(j,0) for j in C) for i in S}
        all_sums={}
        for k in range(4):
            for I in combinations(S,k):
                v=tuple(sum(vectors[i][j] for i in I)%5 for j in range(12))
                self.assertNotIn(v,all_sums)
                all_sums[v]=I
        self.assertEqual(len(all_sums),1+45+990+14190)

    def test_full_w32_binary_comparators(self):
        c=json.loads(CERT.read_text(encoding="utf-8"))["binary_comparator"]
        S=source_supports(model("W32","correlated"))
        for name,pair in (("magnitude",MAGNITUDE_PAIR),("line_swap",LINE_SWAP_PAIR)):
            D=binary_domains(S,pair)
            z=compile_binary(S,D)
            expected=c[name]
            self.assertEqual(z["cubes"],{int(k):v for k,v in expected["cubes"].items()})
            self.assertEqual({k:len(e) for k,e in z["events"].items()},
                             {int(k):v for k,v in expected["events"].items()})
            y=binary_derandomize(z)
            self.assertEqual(y["initial"],{k:Q(z["cubes"][k],2**(2*k)) for k in (2,3)})
            self.assertEqual(y["actual"],{int(k):v for k,v in expected["actual"].items()})
            self.assertEqual("".join(str(y["bits"][i]) for i in S),expected["assignment"])
            x={i:D[i][y["bits"][i]] for i in S}
            self.assertEqual(literal_trades(S,x),y["actual"])
            for k,events in z["events"].items():
                for E,cubes in events.items():
                    self.assertTrue(all(literal_event(S,D,E,bits) for bits in cubes))
        with self.assertRaises(BudgetExceeded):
            compile_binary(S,binary_domains(S),max_partials=1)
        with self.assertRaises(BudgetExceeded):
            candidate_census(S,max_subsets=1)

    def test_affine_double_events_actual(self):
        seen=set()
        for kind in ("W32","W33","Qminus24","dualQminus42"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            for name,motifs in (("D6",source_first_d6(g,A)),("BBo",source_first_bbo(g,A))):
                if not motifs or name in seen:
                    continue
                seen.add(name)
                ids=min(motifs)
                S=source_supports(g,ids)
                for pair in (MAGNITUDE_PAIR,LINE_SWAP_PAIR):
                    D=binary_domains(S,pair)
                    total=0
                    for rest in combinations(ids[1:],2):
                        a=tuple(sorted((ids[0],)+rest))
                        b=tuple(i for i in ids if i not in a)
                        E=tuple(sorted((a,b)))
                        actual=sum(literal_event(S,D,E,bits) for bits in product(range(2),repeat=6))
                        z=affine_event(S,D,E)
                        self.assertEqual(z["count"],actual)
                        self.assertEqual(z["probability"],Q(actual,64))
                        total+=actual
                    if pair==MAGNITUDE_PAIR:
                        self.assertIn(total,(1,2))
                    else:
                        self.assertEqual(total,2 if name=="D6" else 4)
            if len(seen)==2:
                break
        self.assertEqual(seen,{"D6","BBo"})

    def test_bounded_geometries_and_complete_small_binary_census(self):
        for kind in ("W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            A=tuple(range(0,len(g["flags"]),max(1,len(g["flags"])//12)))[:12]
            S=source_supports(g,A)
            z=candidate_census(S)
            expected={}
            for size in (4,6):
                expected[size]=Counter()
                for ids in combinations(S,size):
                    occ=Counter(c for i in ids for c in S[i])
                    if min(occ.values())>=2:
                        expected[size][sum(n==2 for n in occ.values())]+=1
            self.assertEqual(z["hist"],{k:dict(v) for k,v in expected.items()})
            m=magnitude_plan(S,z)
            T=literal_trades(S,m["assignment"])
            self.assertLessEqual(sum(T.values()),m["final_upper"])
            small={i:S[i] for i in tuple(S)[:6]}
            D=binary_domains(small)
            compiled=compile_binary(small,D)
            counts=Counter()
            # Exhaustive independent fixed-sign oracle, not the compiler join.
            for k in (2,3):
                for I in combinations(small,2*k):
                    for left in combinations(I[1:],k-1):
                        a=tuple(sorted((I[0],)+left));b=tuple(i for i in I if i not in a)
                        E=(a,b)
                        for row in product(range(2),repeat=2*k):
                            if literal_event(small,D,E,row):
                                counts[k,E,row]+=1
            expected_cubes={(k,E,row) for k,events in compiled["events"].items()
                            for E,rows in events.items() for row in rows}
            self.assertEqual(set(counts),expected_cubes)
            sol=binary_sat(compiled,node_budget=1000)
            if sol["status"]=="SAT":
                x={i:D[i][sol["bits"][i]] for i in small}
                self.assertEqual(literal_trades(small,x),{2:0,3:0})
            else:
                self.assertEqual(sol["status"],"UNSAT")
                self.assertTrue(all(any(literal_trades(small,{i:D[i][b] for i,b in zip(small,bits)}).values())
                                    for bits in product(range(2),repeat=len(small))))

    def test_solver_and_failure_gates(self):
        E=((0,1),(2,3))
        base=dict(owners=(0,1,2,3),events={2:{E:tuple(product(range(2),repeat=4))},3:{}})
        self.assertEqual(binary_sat(base,1000)["status"],"UNSAT")
        self.assertEqual(binary_sat(base,1)["status"],"UNKNOWN")
        cube=(1,0,1,0)
        base["events"][2][E]=tuple(z for z in product(range(2),repeat=4) if z!=cube)
        sol=binary_sat(base,1000)
        self.assertEqual(sol["status"],"SAT")
        self.assertEqual(tuple(sol["bits"][i] for i in range(4)),cube)
        g=model("W32","correlated")
        S=source_supports(g,range(4))
        with self.assertRaises(BudgetExceeded):
            actual_trades(S,{i:palette()[0] for i in S},max_subsets=0)
        with self.assertRaises(ValueError):
            binary_domains(S,((1,1,1,1),(1,1,1,1)))
        # Explicit non-double, no-singleton typed supports (abstract).
        T={0:((0,0),(0,1),(1,0),(1,1)),1:((0,0),(0,2),(1,0),(1,2)),
           2:((0,0),(0,1),(1,1),(1,2)),3:((0,0),(0,2),(1,0),(1,1))}
        self.assertEqual(affine_event(T,binary_domains(T),E)["status"],"NON_DOUBLE")
        T[3]=((0,0),(0,2),(1,0),(1,3))
        self.assertEqual(affine_event(T,binary_domains(T),E)["status"],"UNSAT")


if __name__=="__main__":
    unittest.main()
