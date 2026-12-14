import copy, json, os, unittest
from gio_weighted_triangles import certificate,extensions
from gio_weighted_triangles_verify import verify,verify_control

P=os.getenv("GIO_TRI_PARENT");D=os.getenv("GIO_TRI_DENSE")

class WeightedTriangleTests(unittest.TestCase):
    def test_exact_profiles(self):
        c=certificate(P,D)
        self.assertEqual(len(c["cases"]),29)
        self.assertEqual(sum(z["analysis"]["exact_mass"] for z in c["cases"]),2*sum(len(z["E"]) for z in c["cases"]))
        z=[x["analysis"] for x in c["cases"]]
        self.assertEqual(sum(len(x["E"]) for x in c["cases"]),5008)
        self.assertEqual(sum(len(x["triangles"]) for x in z),35898)
        self.assertEqual(sum(x["raw_mass"] for x in z),73651)
        self.assertEqual(sum(len(x["adjacent_loads"]) for x in z),11143)
        self.assertEqual(sum(x["adjacent_energy"] for x in z),128898)
        self.assertEqual(sum(len(x["blocks"]) for x in z),181)
        self.assertEqual(sum(x["reuse"]["owners"] for x in z),1138)
        self.assertEqual(sum(x["reuse"]["cycles"] for x in z),211)
        self.assertEqual(sum(x["reuse"]["cross_incidence"] for x in z),6628)
        self.assertEqual([sum(x["tails"][i]["lost"] for x in z) for i in range(5)],
                         [4961,4822,4176,1799,154])
        self.assertFalse(c["global_rank2_proved"])

    def test_extensions(self):
        from itertools import combinations,product
        U=[(0,0),(0,1),(1,0),(1,1)]
        for a in U+[(2,2),(0,2),(2,0)]:
            for i,j in product(range(16),repeat=2):
                B=[x for k,x in enumerate(U) if i>>k&1];C=[x for k,x in enumerate(U) if j>>k&1]
                want=sum(all(len({a[k],b[k],c[k]})==3 for k in (0,1)) for b,c in product(B,C))
                self.assertEqual(extensions(a,B,C),want)
        self.assertEqual(extensions((0,0),[(1,1),(1,2),(2,2)],[(1,1),(2,1),(2,2),(3,3)]),6)

    def test_actual_controls(self):
        c=certificate(P,D)
        self.assertEqual(len(c["controls"]),13)
        self.assertEqual(len(c["shortfalls"]),11)
        self.assertEqual(sum(len(x["E"]) for x in c["controls"]),113)
        self.assertEqual(sum(len(x["owners"]) for x in c["controls"]),162)
        self.assertEqual({x["mode"] for x in c["controls"]},{"balanced","thin"})
        for x in c["controls"]:
            self.assertEqual(x["analysis"]["adjacent_max"],max(x["sizes"])**2)
            self.assertEqual(len(x["E"]),x["sizes"][0]*x["sizes"][1]*x["sizes"][2])

    def test_mutations(self):
        c=certificate(P,D);row=c["cases"][0]
        if D is None:
            from gio_dense_neighborhood import certificate as parent
            case=parent()["cases"][0]
        else:
            from pathlib import Path
            case=json.loads(Path(D).read_text())["cases"][0]
        for key in ("exact_mass","adjacent_energy","weighted_energy_upper"):
            y=copy.deepcopy(row["analysis"]);y[key]+=1
            with self.assertRaises(ValueError):verify(case,row["active"],row["E"],y)
        y=copy.deepcopy(row["analysis"]);y["reuse"]["cross_incidence"]+=1
        with self.assertRaises(ValueError):verify(case,row["active"],row["E"],y)

    def test_two_large_lists(self):
        from itertools import product
        # The thin list can have size one; median still determines error.
        A=[(0,0)];B=[(i,i) for i in range(1,14)];C=[(i,i) for i in range(1,14)]
        self.assertEqual(sum(extensions(a,B,C) for a in A),156)
        self.assertGreaterEqual(2*156,len(A)*len(B)*len(C))

if __name__=="__main__":unittest.main()
