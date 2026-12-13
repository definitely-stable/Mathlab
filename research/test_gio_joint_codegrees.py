import copy
import unittest
from itertools import combinations
from collections import Counter
from gio_joint_codegrees import (joint_extract,sufficient_budget,block_obstruction,
                                 odd_symbols,parity_upper,certificate)
from gio_joint_codegree_verify import verify


class JointTests(unittest.TestCase):
    def test_abstract_obstruction(self):
        for r in (2,3):
            N,E,p=block_obstruction(r)
            n=r**4;d=r*r
            self.assertEqual(N,6*n)
            self.assertEqual(len(E),n*d)
            self.assertEqual(max(Counter(i for e in E for i in e).values()),d)
            self.assertEqual(max(Counter(t for e in E for t in combinations(e,5)).values()),1)
            # Every right block is a whole four-set, not just a pair.
            blocks=Counter(e[2:] for e in E)
            self.assertEqual(len(blocks),n)
            self.assertEqual(set(blocks.values()),{d})
            for z in (range(n//2),range(2*n,2*n+n//2)):
                Z=set(z)
                self.assertGreaterEqual(sum(not Z.intersection(e) for e in E),p["retained_lower"])
            c=joint_extract(N,E,{4:1},len(E))
            self.assertLessEqual(verify(N,E,c),n)
            self.assertEqual(c["status"],"MAXIMAL_SHORTFALL")

    def test_joint_resilience_small_exhaustive(self):
        pool=list(combinations(range(8),6))[:8]
        for bits in range(256):
            E=[e for j,e in enumerate(pool) if bits>>j&1]
            for caps in ({1:3,2:2},{1:4,3:3,4:3},{2:2,4:3}):
                for T in (1,2,3):
                    rec=joint_extract(8,E,caps,T)
                    verify(8,E,rec)
                    B=sufficient_budget(T,caps)
                    if B<=2:
                        worst=min(sum(not set(z).intersection(e) for e in E)
                                  for j in range(B+1) for z in combinations(range(8),j))
                        if worst>=T:
                            self.assertEqual(rec["status"],"TARGET_REACHED")
                    if rec["status"]=="MAXIMAL_SHORTFALL":
                        self.assertLessEqual(len(rec["cover"]),B)

    def test_saturation_mutations(self):
        E=sorted([(0,1,2,3,4,5),(0,1,6,7,8,9)])
        c=joint_extract(10,E,{2:1,4:1},2)
        self.assertEqual(verify(10,E,c),1)
        for key,value in (("selected",[]),("cover",[]),("saturated",{"2":[],"4":[]}),
                          ("status","TARGET_REACHED"),("max_codegrees",{"2":2,"4":1})):
            bad=copy.deepcopy(c);bad[key]=value
            with self.assertRaises((ValueError,KeyError)):
                verify(10,E,bad)
        self.assertEqual(verify(10,E,joint_extract(10,E,{2:2,4:1},2)),2)

    def test_parity_exact_small_pair_spaces(self):
        # Exhaustive unordered pairs of distinct source flags in a complete
        # incidence fixture are valid only for the generic nonzero syndromes;
        # use actual GQ for zero-vs-four (unique common point/line).
        from gio_generalized_gq import model
        m=model("Qminus24")
        counts=Counter()
        for i,j in combinations(range(len(m["flags"])),2):
            p,l=m["flags"][i];q,k=m["flags"][j]
            key=(odd_symbols([m["f"][p],m["f"][q]]),
                 odd_symbols([m["g"][l],m["g"][k]]))
            counts[key]+=1
        for (p,l),c in counts.items():
            k,h=len(p),len(l)
            if (k,h) not in ((0,0),(0,2),(2,0)):
                self.assertLessEqual(c,parity_upper(m["s"],m["t"],m["aP"],m["aL"],k,h))
        self.assertEqual(odd_symbols([(0,1),(1,2),(2,3),(0,3)]),())
        self.assertEqual(parity_upper(2,4,8,10,2,4),9)
        self.assertEqual(parity_upper(2,4,8,10,4,2),15)

    def test_real_and_parent_binding(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),8)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),3993)
        self.assertFalse(c["container_theorem"])
        for x in c["cases"]:
            self.assertEqual(sum(v["incidences"] for v in x["parity"]["strata"].values()),
                             15*len(x["edges"]))
            self.assertFalse(set(x["parity"]["strata"])&{"0,0","0,2","2,0"})
            for rec in x["receipts"]:
                verify(x["n"],[e[1] for e in x["edges"]],rec)
        self.assertEqual(len(c["abstract_controls"]),3)


if __name__=="__main__":
    unittest.main()
