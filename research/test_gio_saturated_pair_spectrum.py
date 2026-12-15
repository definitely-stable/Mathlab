import copy,json,os,unittest
from fractions import Fraction as Q
from itertools import combinations,product
from gio_saturated_pair_spectrum import certificate,extract,formal,spectral
from gio_saturated_pair_spectrum_verify import verify,verify_formal,graph_audit

P=os.getenv("GIO_SAT_PARENT");D=os.getenv("GIO_SAT_DENSE")

class SaturatedPairTests(unittest.TestCase):
    def test_exact_profiles(self):
        c=certificate(P,D);self.assertEqual(len(c["cases"]),29)
        self.assertEqual(sum(len(x["receipts"]) for x in c["cases"]),116)
        rows=[z for x in c["cases"] for z in x["receipts"]]
        a=[z["extraction"] for z in rows];s=[z["selector"]["spectral"] for z in rows]
        self.assertEqual(sum(z["status"]=="TARGET_REACHED" for z in a),67)
        self.assertEqual(sum(z["status"]=="MAXIMAL_SHORTFALL" for z in a),49)
        self.assertEqual(sum(len(z["selected"]) for z in a),4588)
        self.assertEqual(sum(len(z["saturated_vertices"]) for z in a),1495)
        self.assertEqual(sum(len(z["saturated_pairs"]) for z in a),9977)
        self.assertEqual(sum(len(z["forbidden"]) for z in a),4901)
        self.assertEqual(sum(len(z["residual"]) for z in a),1972)
        self.assertEqual(sum(len(z["exceptions"]) for z in a),571)
        self.assertEqual(sum(z["m"] for z in s),2078)
        self.assertEqual(sum(z["cycle_count"] for z in s),110)
        self.assertEqual(sum(z["cycle_count"]>0 for z in s),108)
        self.assertEqual(sum(z["bad_adjacent"] for z in s),40)
        self.assertEqual(sum(z["bad_nonadjacent"] for z in s),43)
        self.assertEqual(sum(z["covered"] for z in s),50)
        self.assertTrue(all(z["cover_qualified"] for z in s))
        self.assertFalse(c["uniform_rank2_proved"])
        self.assertTrue(any(z["extraction"]["status"]=="MAXIMAL_SHORTFALL" for x in c["cases"] for z in x["receipts"]))
        self.assertTrue(any(z["selector"]["spectral"]["cycle_count"]>0 for x in c["cases"] for z in x["receipts"]))

    def test_exhaustive_saturation(self):
        pool=list(combinations(range(8),6))[:8];success=shortfall=0
        for mask in range(256):
            E=[e for i,e in enumerate(pool) if mask>>i&1]
            for L1,L2,T in product((1,2,3),(1,2,3),(1,2,4)):
                z=extract(8,E,L1,L2,T)
                if z["status"]=="MAXIMAL_SHORTFALL":
                    shortfall+=1
                    self.assertLessEqual(set(z["exceptions"]),set(z["selected"]))
                else:success+=1
                self.assertLessEqual(z["forbidden_degree"]*L2,5*(L1-1))
        self.assertEqual((success,shortfall),(3283,3629))

    def test_bipartite_spectral(self):
        # Exhaustive K3,3 edge subgraphs and several distinct pair relations.
        pool=[([0,i],[1,j],3*i+j) for i,j in product(range(3),repeat=2)]
        qualified=0
        for mask in range(512):
            G=[e for k,e in enumerate(pool) if mask>>k&1]
            ids=[e[2] for e in G];allpairs=list(combinations(ids,2))
            for F in ([],allpairs,[p for p in allpairs if p[0]//3==p[1]//3],
                      [p for p in allpairs if p[0]%3==p[1]%3],allpairs[::3]):
                C,z=graph_audit(G,F,set())
                E=sorted(C)
                self.assertEqual(spectral(G,E,F,set()),z)
                qualified+=z["cover_qualified"]
                z2=graph_audit(G,F,C)[1]
                self.assertEqual(spectral(G,E,F,C),z2)
                qualified+=z2["cover_qualified"]
        self.assertEqual(qualified,5086)

    def test_formal(self):
        for z in certificate(P,D)["ledgers"]:self.assertTrue(verify_formal(z))
        z=formal(17,5,0,Q(1,3),Q(3,2),7);self.assertTrue(verify_formal(z))
        for k,v in (("selector_probability","1"),("h",0),("quadratic_coefficient","0")):
            y=copy.deepcopy(z);y[k]=v
            with self.assertRaises(ValueError):verify_formal(y)

    def test_mutations(self):
        if P is None:
            from gio_weighted_triangles import certificate as parent
            from gio_dense_neighborhood import certificate as dense
            p=parent();d=dense()
        else:
            from pathlib import Path
            p=json.loads(Path(P).read_text());d=json.loads(Path(D).read_text())
        old=p["cases"][0];case=d["cases"][0];z=certificate(P,D)["cases"][0]
        for k in ("trace4","trace6","bound"):
            y=copy.deepcopy(z);y["receipts"][0]["selector"]["spectral"][k]+=1
            with self.assertRaises(ValueError):verify(case,old,y)
        y=copy.deepcopy(z);y["receipts"][0]["extraction"]["forbidden_degree"]+=1
        with self.assertRaises(ValueError):verify(case,old,y)

if __name__=="__main__":unittest.main()
