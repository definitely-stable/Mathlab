"""F17-D: literal owner arcs, typed overlap projection and exact conflict count."""
from itertools import product, permutations, combinations
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3c_intrinsic_defect import direct_original_owner_conflicts
from test_gio_t3f17c2_incidence_kernel import rows, forbidden
from test_gio_t3f17c3a_psd_rowtop import pairings


def typed_arcs(flags,f,g):
    R,S=rows(flags)
    P={((p,l),(q,l)) for l,ps in S.items()
       for p,q in product(ps,repeat=2) if p!=q and set(f[p])&set(f[q])}
    L={((p,l),(p,m)) for p,ls in R.items()
       for l,m in product(ls,repeat=2) if l!=m and set(g[l])&set(g[m])}
    E={(a,b) for a,b in product(flags,repeat=2) if a!=b and (
        (a[0]==b[0] and set(g[a[1]])&set(g[b[1]])) or
        (a[1]==b[1] and set(f[a[0]])&set(f[b[0]])))}
    assert not P&L
    assert P|L==E
    assert all((b,a) in E for a,b in E)
    assert len(E)==2*len({frozenset((a,b)) for a,b in E})
    return R,S,P,L,E


def overlap(R,labels):
    return sum(len(set(labels[p])&set(labels[q]))
               for p,q in product(R,repeat=2) if p!=q and R[p]&R[q])


def verify(flags,f,g):
    R,S,P,L,E=typed_arcs(flags,f,g)
    assert not forbidden(R)[0]
    for A,D,labels,coord in ((P,R,f,0),(L,S,g,1)):
        assert all(len(set(labels[q]))==2 for q in D)
        assert len({tuple(sorted(labels[q])) for q in D})==len(D)
        image={(a[coord],b[coord]) for a,b in A}
        pairs={(q,z) for q,z in product(D,repeat=2)
               if q!=z and D[q]&D[z] and set(labels[q])&set(labels[z])}
        assert image==pairs and len(image)==len(A)
        assert len(A)==overlap(D,labels)
    assert len(E)==overlap(R,f)+overlap(S,g)
    return len(E)//2


class TestOriginalConflict(unittest.TestCase):
    def test_exhaustive_small_sources(self):
        universe=list(product(range(3),range(3)))
        labels=list(combinations(range(3),2))
        count=0
        for mask in range(1<<len(universe)):
            flags=[a for i,a in enumerate(universe) if mask>>i&1]
            R,_=rows(flags)
            if forbidden(R)[0]:
                continue
            for f,g in product(permutations(labels),repeat=2):
                verify(flags,f,g);count+=1
        self.assertGreater(count,10000)

    def test_historical_original_and_deletion_sources(self):
        for name in ("W32","W33","doubleW32","dualQminus42","wenger3"):
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                J=verify(src["flags"],maps["f"],maps["g"])
                self.assertEqual(J,direct_original_owner_conflicts(src,maps)["J"])
                reduced=src["flags"][::2]
                self.assertLessEqual(verify(reduced,maps["f"],maps["g"]),J)

    def test_ordered_product_and_degree_sum_boundaries(self):
        # The arc indicator is a sum over the actual cartesian product,
        # not over unordered pairs; diagonal entries are always excluded.
        for n in range(5):
            pairs=list(combinations(range(n),2))
            for mask in range(1<<len(pairs)):
                edges={e for i,e in enumerate(pairs) if mask>>i&1}
                def adj(a,b):
                    return a!=b and tuple(sorted((a,b))) in edges
                arcs={(a,b) for a,b in product(range(n),repeat=2) if adj(a,b)}
                self.assertEqual(len(arcs),sum(int(adj(a,b))
                    for a in range(n) for b in range(n)))
                self.assertEqual(len(arcs),sum(sum(adj(a,b) for a in range(n))
                    for b in range(n)))
                self.assertEqual(len(arcs),2*len(edges))
        # One shared point, one shared line, diagonal and isolated flag.
        flags=[(0,0),(0,1),(1,0),(2,2)]
        f=g=[(0,1),(0,2),(3,4)]
        _,_,P,L,E=typed_arcs(flags,f,g)
        self.assertEqual((len(P),len(L),len(E)),(2,2,4))
        self.assertEqual(verify(flags,f,g),2)
        self.assertEqual(verify([],f,g),0)

    def test_material_hypotheses(self):
        # C4: repeated joins collapse distinct owner arcs under projection.
        flags=list(product(range(2),repeat=2));f=g=[(0,1),(0,2)]
        R,S,P,L,E=typed_arcs(flags,f,g)
        self.assertTrue(forbidden(R)[0])
        self.assertGreater(len(E),overlap(R,f)+overlap(S,g))
        # Noninjective pair labels: one original conflict, two shared symbols.
        flags=[(0,0),(1,0)];f=[(0,1),(0,1)];g=[(0,1)]
        R,S,P,L,E=typed_arcs(flags,f,g)
        self.assertFalse(forbidden(R)[0])
        self.assertEqual(len(E),2)
        self.assertEqual(overlap(R,f)+overlap(S,g),4)


if __name__=="__main__":
    unittest.main()
