"""F17-E: exact fixed source constants and integrated original resource ledger."""
from itertools import product
from fractions import Fraction as F
import unittest
from gio_t3d4_few_outliers import original_source_case
from gio_t3d5_positive_tail import source_adjacency, witness_for_fixture
from gio_t3d7_local_psd_rowtop import row_top_local_energy, source_local_constants, integrated_local_ledger
from test_gio_t3f17c2_incidence_kernel import rows
from test_gio_t3f17c3b_centered_overlap import center_product, verify_pairings
from test_gio_t3f17c1_gram_kernel_occupancy import check
from test_gio_t3f17c5_source_envelopes import envelopes
from test_gio_t3f17d_original_conflict import verify


class TestUnifiedSource(unittest.TestCase):
    def test_fixed_source_constants(self):
        for b,C,ell,M in product((1,2,5),(0,1,3),(0,2),(0,1,2,11)):
            v=(b+1)*(b*b+1+C);n=(b+1)*v;a=2*v+3
            j=b*(b+1)*a+ell*v+(M+1)//2
            J=2*j;G=2*v*b*(b+1)+2*(b+2)*j+2*(b+1)*v*a
            old=source_local_constants(b,C,ell,M)
            self.assertEqual((v,n,a,j,J,G),tuple(old[k] for k in (
                "source_V0","source_N0","alphabet_a0","each_collinearity_conflict_j0",
                "original_owner_conflict_J0","original_pencil_Gram_G0")))
            self.assertLessEqual(2*b*(b+1)*a+2*ell*v+M,2*j)

    def test_original_certificate_fixed_before_maps(self):
        # Fixed parameters chosen for these finite fixtures, not a family existence claim.
        for name,b,C,ell,M in (("W32",2,0,2,100),("doubleW32",2,100,2,1000),
                                ("wenger3",1,3,1,100)):
            const=source_local_constants(b,C,ell,M)
            v=const["source_V0"];a0=const["alphabet_a0"]
            J0=const["original_owner_conflict_J0"];G0=const["original_pencil_Gram_G0"]
            for scheme in ("lex","correlated"):
                src,maps=original_source_case(name,scheme)
                s,t=src["s"],src["t"];r=min(s,t)
                flags=src["flags"];R,S=rows(flags)
                aP=len({x for pair in maps["f"] for x in pair})
                aL=len({x for pair in maps["g"] for x in pair})
                envelopes(len(R),len(S),len(flags),s,t,b,C,r,aP,aL)
                for p in list(R)+[-1]:
                    self.assertLessEqual(sum(a[0]==p for a in flags),t+1)
                for l in list(S)+[-1]:
                    self.assertLessEqual(sum(a[1]==l for a in flags),s+1)
                for U,V,ss,tt,side,key,a in ((R,S,s,t,"point","f",aP),(S,R,t,s,"line","g",aL)):
                    nbr=src["neighbors_"+side];A,k=source_adjacency(nbr)
                    P,D=center_product(A,k,ell*r);W=witness_for_fixture(name,src,side,ell)
                    O,B=verify_pairings(A,k,ell*r,P,D,W,maps[key],a)
                    G,O2=check(U,maps[key],{i:x for i,x in enumerate(nbr)},k,max(0,ss-tt-2),tt+1)
                    self.assertEqual(O,O2)
                    self.assertLessEqual(B,M*r**4)
                    self.assertLessEqual(O,J0*r**4)
                    self.assertLessEqual(G*G,G0*G0*r**11)
                J=verify(flags,maps["f"],maps["g"])
                self.assertLessEqual(J,J0*r**4)

    def test_original_ledger_inner_threshold(self):
        for b,C,ell,M in ((1,3,0,11),(2,0,2,1),(3,5,1,4)):
            d=integrated_local_ledger(b,C,ell,M,F(2**41),F(1,98304))
            a=d["source"];sel=d["selector"];mom=d["moments"]
            eps=F(d["closure"]["eps"]);r0=int(d["closure"]["sufficient_r0"])
            T=sel["T"];K=sel["K"];BK=mom["BK"];L4=mom["L4"];L6=mom["L6"]
            self.assertLessEqual(1+36*a["source_N0"]*T*T,L6)
            self.assertLessEqual(16*(b+1)*(K+1)*a["source_N0"]*T*a["original_pencil_Gram_G0"],BK*BK)
            self.assertLessEqual(16*BK*T*L4,mom["D"]**2)
            for r in (r0,r0+1,2*r0):
                self.assertLessEqual(4**8*BK**4*T**4*L4**4,eps**8*r)


if __name__=="__main__":
    unittest.main()
