"""Independent C2-D6 finite checks, not a proof of external theorems."""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations
from math import comb
import unittest

from gio_generalized_gq import model
from hyp105_aa4_branch_a_integrated_referee import actual_edges, physical_d6
from frontier_c2_d6_heavy import (freeze_heavy, conflict_graph, heavy_block,
    cycle_lift, disjoint_blocks, local_gate, product_ledger)


class FrontierC2D6(unittest.TestCase):
    def test_literal_blocks_and_cycles(self):
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            I=set(range(len(g["flags"])))
            adj,owners=actual_edges(g,I)
            for threshold in (0,2):
                z=freeze_heavy(g,threshold)
                corners={u for u in adj if len(adj[u])>threshold}
                self.assertEqual(z["corners"],corners)
                self.assertEqual(z["edges"],{e:i for e,i in owners.items() if set(e)&corners})
                A={i for i in I if i%3!=0}
                if not A&set(z["edges"].values()):
                    continue
                b=heavy_block(g,z,A)
                self.assertTrue(set(b["owners"])<=A)
                self.assertEqual(len(b["owners"]),len(b["edge_owner"]))
                self.assertLessEqual(b["n"],2*len(corners))
                self.assertGreaterEqual(b["density"],Q(len(b["independent"]),16*g["aP"]*g["aL"]))
                self.assertFalse(any(conflict_graph(g,b["owners"]).values()))
                # Independently restrict the inherited rainbow census to the selected diagonals.
                full=physical_d6(g,b["owners"])
                expected={}
                for ids,cycle in full.items():
                    edges={tuple(sorted((u,v))) for u,v in zip(cycle,cycle[1:]+cycle[:1])}
                    if edges<=set(b["edge_owner"]):
                        expected[ids]=cycle
                self.assertEqual(cycle_lift(g,b),expected)

    def test_nonvacuous_owner_cycle(self):
        # Obtain a literal D6 fixture from a genuine geometry; freeze its
        # six actual edges and coherent bits induced by cyclic parity.
        for kind in ("W32","W33","W34"):
            g=model(kind,"correlated")
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%2==0}
            d6=physical_d6(g,A)
            if not d6:
                continue
            ids,cyc=min(d6.items())
            _,own=actual_edges(g,ids)
            es={tuple(sorted((u,v))) for u,v in zip(cyc,cyc[1:]+cyc[:1])}
            bits={(axis,v[axis]):i%2 for i,v in enumerate(cyc) for axis in (0,1)}
            block=dict(owners=ids,edge_owner={e:own[e] for e in es},bits=bits)
            # Original conflicts can occur only across nonadjacent owner
            # edges if their factor labels coincide, impossible in D6.
            self.assertEqual(cycle_lift(g,block),{ids:cyc})
            return
        self.fail("no nonvacuous D6 fixture in genuine bounded geometries")

    def test_disjoint_block_product(self):
        g=model("W32","lex")
        n=len(g["flags"])
        z=freeze_heavy(g,0)
        x=disjoint_blocks(g,z,n//2,[0])
        sets=[b["owners"] for b in x["blocks"]]
        self.assertGreater(len(x["harvested"]),n//2-1)
        self.assertEqual(len(set(x["harvested"])),sum(map(len,sets)))
        self.assertEqual(set(x["harvested"])|set(x["untouched"])|{0},set(range(n)))
        self.assertTrue(all(not set(a)&set(b) for a,b in combinations(sets,2)))
        p=product_ledger(range(1,n),sets,6)
        self.assertGreaterEqual(p["omitted_lower"],Q(p["harvested"],12))
        self.assertEqual(p["global_size_bound"]+p["omitted_lower"],n-1)
        with self.assertRaises(ValueError):
            product_ledger(range(4),[(0,1),(1,2)],6)

    def test_formal_adaptive_gate(self):
        # FORMAL theorem constants only: no numerical external validation.
        C,delta,k0=Q(2),Q(1,100),Q(1)
        for a in (2,10**3,10**10):
            # n=a^5, r=a^2, m=r*n; concentrated epsilon=1/2 scaling.
            n=a**5
            m=a**7
            g=local_gate(n,m,C,delta,k0)
            self.assertEqual(g["B"],200)
            if "u" in g:
                self.assertLessEqual(g["u"]**2,g["alpha_lower"]**3)
                self.assertLessEqual(g["u"]**5,Q(g["h_lower"],m))
                if g["u"]:
                    self.assertEqual(g["tau"],Q(1152*200,g["u"]))
            if g["admissible"]:
                self.assertLessEqual(g["local_container_size"],Q(m)*(1-Q(1,400)))
        self.assertFalse(local_gate(10,9,C,delta,10)["admissible"])
        self.assertTrue(local_gate(10**100,10**140,C,delta,k0)["admissible"])
        with self.assertRaises(ValueError):
            local_gate(3,4,C,delta,k0)


if __name__=="__main__":
    unittest.main()
