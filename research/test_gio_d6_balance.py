import copy
import unittest
from itertools import combinations
from gio_d6_balance import (certificate,proportional_caps,rank_max,thin,partition_right,
                            ordinary_cycles)
from gio_d6_balance_verify import verify,verify_thinning


class D6BalanceTests(unittest.TestCase):
    def test_exact_proportional_thinning_exhaustive(self):
        pool=list(combinations(range(8),6))[:8]
        for bits in range(256):
            E=[e for j,e in enumerate(pool) if bits>>j&1]
            M=len(E)
            for T in (range(1,M//2+1) if M>=2 else (M,)):
                row=thin(8,E,T)
                self.assertEqual(len(verify_thinning(E,row)),T)
                if M>=2:
                    caps=proportional_caps(M,T,rank_max(E))
                    self.assertTrue(all(caps[j]*M>=8*__import__("math").comb(6,j)*T*rank_max(E)[j]
                                        for j in caps))

    def test_domain_and_partition(self):
        for M,T,delta in ((1,1,{1:1}),(8,5,{1:2}),(8,1,{1:0}),(8,1,{5:1})):
            with self.assertRaises(ValueError):proportional_caps(M,T,delta)
        U=(0,1,2);Y=tuple(range(3,14))
        blocks=partition_right(U,Y)
        self.assertEqual([len(x) for x in blocks],[3,3,3,2])
        self.assertEqual(tuple(y for block in blocks for y in block),Y)
        self.assertLessEqual(sum(len(U)+len(x) for x in blocks),len(U)+2*len(Y))
        with self.assertRaises(ValueError):partition_right(U,(2,4))

    def test_abstract_concentrated_cycle_control(self):
        # K_{3,m}: every simple C6 has a high-gamma adjacent-edge omission.
        # This is NOT a source geometry or a counterexample to GIO itself.
        for m in (3,4,5,8):
            U=[(i,i) for i in range(3)];Y=[(i+3,i+3) for i in range(m)]
            E=[(u,v,i) for i,(u,v) in enumerate((u,v) for u in U for v in Y)]
            cycles=ordinary_cycles(E)
            self.assertEqual(len(cycles),m*(m-1)*(m-2))
            self.assertTrue(all(sum(cycle[i] in U and cycle[(i+2)%6] in U
                                    for i in range(6))==3 for cycle in cycles.values()))

    def test_real_cases_and_independent_transfer(self):
        c=certificate();self.assertEqual(len(c["cases"]),9)
        self.assertFalse(c["container_theorem"])
        self.assertEqual(sum(len(x["d6_cycles"]) for x in c["cases"]),2223)
        for x in c["cases"]:
            self.assertEqual(verify(x),len(x["d6_cycles"]))
            self.assertEqual(sum(z["incidences"] for z in x["moments"]["rows"]),6*len(x["d6_cycles"]))
            if x["partition"] is not None:self.assertGreater(x["partition"]["cycles_total"],0)

    def test_receipt_mutations(self):
        c=certificate()["cases"][0]
        for key,value in (("E3",0),("E4",0)):
            x=copy.deepcopy(c);x["moments"][key]=value
            with self.assertRaises(ValueError):verify(x)
        x=copy.deepcopy(c);x["moments"]["rows"][0]["walk4"]+=1
        with self.assertRaises(ValueError):verify(x)
        x=copy.deepcopy(c);x["partition"]["blocks"][0]["m"]+=1
        with self.assertRaises(ValueError):verify(x)
        x=copy.deepcopy(c);x["full_family_thinning"]["caps"]["1"]+=1
        with self.assertRaises(ValueError):verify(x)


if __name__=="__main__":
    unittest.main()
