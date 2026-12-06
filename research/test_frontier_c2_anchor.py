"""Independent C2-next incidence, endpoint and mixed-role falsifiers."""
from collections import Counter, defaultdict
from itertools import combinations, product
import unittest

from gio_generalized_gq import model
from frontier_c2_anchor import (anchor_pair_count,anchor_projection_table,
    select_representatives,role_bounds,endpoint_certificate)


def literal_chains(g):
    """Enumerate source length-three paths from flags, not stored projection."""
    out={}
    for p,l in g["flags"]:
        for q in g["lines"][l]:
            if q==p:
                continue
            for z in g["on"][p]:
                if z==l:
                    continue
                assert (q,z) not in g["flag_to_id"]
                a=tuple(sorted(g["flag_to_id"][f] for f in ((q,l),(p,l),(p,z))))
                assert a not in out
                out[a]=(q,z)
    assert len(set(out.values()))==len(out)
    return out


class FrontierC2Anchor(unittest.TestCase):
    def test_exact_anchor_extensions(self):
        for kind in ("W32","W33","Qminus24","dualQminus42","W34"):
            g=model(kind,"correlated")
            direct=literal_chains(g)
            self.assertEqual(direct,anchor_projection_table(g))
            counts1=Counter(i for a in direct for i in a)
            counts2=Counter(s for a in direct for s in combinations(a,2))
            self.assertEqual(set(counts1.values()),{3*g["s"]*g["t"]})
            self.assertEqual(len(counts1),len(g["flags"]))
            for i,j in combinations(range(len(g["flags"])),2):
                self.assertEqual(anchor_pair_count(g,i,j),counts2[i,j])
            self.assertLessEqual(max(counts2.values()),2*max(g["s"],g["t"]))
            if kind=="W32":
                for a in combinations(range(14),3):
                    self.assertEqual(sum(set(a)<=set(b) for b in direct),int(a in direct))

    def test_cauchy_selection_and_reject_duplicates(self):
        a,b,c,d=(tuple(range(6*i,6*i+6)) for i in range(4))
        x=select_representatives({(0,0):[b,a,c],(1,1):[d],(2,2):[]})
        self.assertEqual((x["total"],x["moment"],x["cauchy_lower"]),(4,10,2))
        self.assertEqual(x["edges"],(a,d))
        self.assertEqual(select_representatives({})["cauchy_lower"],0)
        for groups in ({(0,0):[a,a]},{(0,0):[a],(1,1):[a]},{(0,0):[(0,1)]}):
            with self.assertRaises(ValueError):
                select_representatives(groups)
        for sizes in product(range(4),repeat=4):
            groups={}
            n=0
            for j,size in enumerate(sizes):
                groups[j]=[tuple(range(6*(n+i),6*(n+i+1))) for i in range(size)]
                n+=size
            z=select_representatives(groups)
            self.assertEqual(len(z["edges"]),sum(s>0 for s in sizes))
            self.assertEqual(z["moment"],sum(s*s for s in sizes))
            self.assertGreaterEqual(len(z["edges"]),z["cauchy_lower"])

    def test_role_formula(self):
        for s,t,d in ((2,4,1),(4,2,7),(8,8,30)):
            b=role_bounds(s,t,d)
            R,A=b["residual"],b["anchor"]
            self.assertEqual(b["total"][1],R[1]+A[1])
            self.assertEqual(b["total"][2],R[2]+2*min(R[1],A[1])+A[2])
            self.assertEqual(b["total"][3],2+3*min(R[2],A[1])+3*min(R[1],A[2]))
            self.assertEqual(b["total"][4],8+6*min(R[2],A[2]))
            self.assertEqual(b["total"][5],20)
            self.assertEqual(b["total"][6],1)
        with self.assertRaises(ValueError):
            role_bounds(2,2,0)

    def test_actual_produced_endpoint_selection(self):
        nonzero=0
        for kind,scheme in (("W32","lex"),("W32","correlated"),("W33","correlated"),
                            ("Qminus24","correlated"),("dualQminus42","correlated"),("W34","correlated")):
            g=model(kind,scheme)
            A=set(range(len(g["flags"])))
            if kind=="W34":
                A={i for i in A if i%3==0}
            C=set(A) if kind=="W32" else {i for i in A if i%2==0}
            x=endpoint_certificate(g,A,C)
            raw=x["raw_rows"]
            nonzero+=len(raw)
            table=literal_chains(g)
            buckets=defaultdict(list)
            for ids,res,anc in raw:
                self.assertTrue(set(res)<=C and set(anc)<=A)
                buckets[table[anc]].append(ids)
            expected=tuple(sorted(min(z) for z in buckets.values()))
            self.assertEqual(x["selection"]["edges"],expected)
            self.assertEqual(x["selection"]["moment"],sum(len(z)**2 for z in buckets.values()))
            self.assertGreaterEqual(len(expected),x["path_cauchy_lower"])
            self.assertLessEqual(x["selection"]["moment"],x["path_moment"])
            # Independent role containment counts, not a reuse of role_counts.
            F=x["selected_rows"]
            for (a,b),upper in x["bounds"]["mixed"].items():
                keys={(rr,aa) for _,res,anc in F for rr in combinations(res,a)
                      for aa in combinations(anc,b)}
                maximum=max((sum(set(rr)<=set(res) and set(aa)<=set(anc)
                                 for _,res,anc in F) for rr,aa in keys),default=0)
                self.assertEqual(maximum,x["selected_role_max"].get((a,b),0))
                self.assertLessEqual(maximum,upper)
            for j in (1,2,3):
                keys={rr for _,res,_ in raw for rr in combinations(res,j)}
                mx=max((sum(set(rr)<=set(res) for _,res,_ in raw) for rr in keys),default=0)
                self.assertLessEqual(mx,x["bounds"]["residual"][j])
        self.assertGreater(nonzero,0)


if __name__=="__main__":
    unittest.main()
