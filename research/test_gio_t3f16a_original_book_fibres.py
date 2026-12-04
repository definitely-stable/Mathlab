"""F16-A exact original FULL/CORE layers and asymmetric typed caps."""
from collections import Counter
from itertools import product, combinations
import unittest

from gio_t3c2_partial_books import make_model, selected_mask, full_core_book


def audit_layers(flags, f, g, A, C, side):
    A, C = set(A), set(C)
    assert C <= A <= set(range(len(flags)))
    if side == "line":
        flags = [z[::-1] for z in flags]
        f, g = g, f
    # Row counts from actual original IDs, no completed incidences.
    R = {p:sum(q==p for q,l in flags) for p in set(p for p,l in flags)}
    d = max(R.values(),default=0)
    ra, rc = Counter(), Counter()
    for ids, counter in ((A,ra),(C,rc)):
        for i in ids:
            p,l = flags[i]
            assert len(g[l]) == 2
            counter.update((p,y) for y in g[l])
    # Original conflict edges, independently from both shared-factor clauses.
    J = {i:set() for i in C}
    for i,j in combinations(C,2):
        p,l = flags[i]
        q,m = flags[j]
        if (p==q and set(g[l])&set(g[m])) or (l==m and set(f[p])&set(f[q])):
            J[i].add(j)
            J[j].add(i)
    K = max(map(len,J.values()),default=0)
    symbols = set(y for p,l in flags for y in g[l])
    for p in R:
        assert sum(ra[p,y] for y in symbols) == 2*sum(flags[i][0]==p for i in A)
        assert sum(ra[p,y] for y in symbols) <= 2*R[p] <= 2*d
        for y in symbols:
            layer = {i for i in C if flags[i][0]==p and y in g[flags[i][1]]}
            assert rc[p,y] == len(layer)
            assert all(layer-{i} <= J[i] for i in layer)
            assert len(layer) <= K+1
    kernels = {}
    for p,j in product(R,repeat=2):
        k = sum(ra[p,y]*rc[j,y] for y in symbols)
        # Independent literal named FULL/CORE pairs with shared other symbol.
        keys = {(a,c,y) for a in A for c in C
                if flags[a][0]==p and flags[c][0]==j
                for y in set(g[flags[a][1]])&set(g[flags[c][1]])}
        assert k == len(keys)
        assert k <= 2*d*(K+1)
        kernels[p,j] = k
    return kernels, d, K


class TestF16A(unittest.TestCase):
    def test_all_729_three_state_sources(self):
        # Six source flags; independently deleted, FULL-only, or CORE.
        flags = list(product(range(2),range(3)))
        f = [(0,1),(1,2)]
        g = [(0,1),(1,2),(0,2)]
        for states in product(range(3),repeat=6):
            A = {i for i,x in enumerate(states) if x}
            C = {i for i,x in enumerate(states) if x==2}
            for side in ("point","line"):
                audit_layers(flags,f,g,A,C,side)

    def test_asymmetric_and_full_only_anchor(self):
        flags = [(0,0),(0,1),(0,2),(1,0)]
        f = [(0,1),(1,2)]
        g = [(0,1),(1,2),(0,2)]
        A, C = {0,1,2,3}, {0}
        kp, dp, K = audit_layers(flags,f,g,A,C,"point")
        kl, dl, _ = audit_layers(flags,f,g,A,C,"line")
        self.assertEqual((dp,dl,K),(3,2,0))
        self.assertEqual(kp[0,0],4)
        self.assertEqual(kl[0,0],3)
        cp,_,_ = audit_layers(flags,f,g,C,C,"point")
        self.assertEqual(cp[0,0],2)
        self.assertNotEqual(kp,cp)

    def test_real_and_non_gq_historical_books(self):
        for args in (("W32","lex","full"),("W32","lex","mixed"),
                     ("W33","correlated","mixed"),
                     ("switchedDoubleW32","correlated","mixed"),
                     ("dualQminus42","lex","mixed")):
            m = make_model(args[0],args[1])
            A,C = selected_mask(m,args[2])
            for side in ("point","line"):
                with self.subTest(case=args,side=side):
                    k,d,K = audit_layers(m["flags"],m["f"],m["g"],A,C,side)
                    old = full_core_book(m,A,C,side)
                    self.assertEqual(d,m["t"]+1 if side=="point" else m["s"]+1)
                    self.assertEqual(K,old["max_J_core_degree"])
                    # Historical full book counts every source kernel once for
                    # each original oriented pair index and collinear q.
                    grouped = Counter()
                    for j,x,a,p,q,af,cf,y in old["book_keys"]:
                        grouped[p,j] += 1
                        self.assertGreater(k[p,j],0)
                    self.assertEqual(sum(grouped.values()),old["source_book"])


if __name__ == "__main__":
    unittest.main()
