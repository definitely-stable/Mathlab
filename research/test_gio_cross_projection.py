import copy,json,os,unittest
from fractions import Fraction as Q
from gio_cross_projection import certificate,ledger
from gio_cross_projection_verify import verify,verify_ledger

P=os.getenv("GIO_CROSS_PARENT");D=os.getenv("GIO_CROSS_DENSE")

class CrossProjectionTests(unittest.TestCase):
    def test_exact_profiles(self):
        c=certificate(P,D);self.assertEqual(len(c["cases"]),29)
        totals={"cross":6628,"degenerate":2758,"typed":2513,"proper":1357,"available":1271,
                "unavailable":86,"strict_proj":1252,"rawpaths":4339,"rawzero":86,"positive":695,
                "bbo":1105,"strict_bbo":1093,"middle":817,"available_middle":740,"max_middle":72}
        self.assertEqual({k:sum(x["analysis"]["counts"][k] for x in c["cases"]) for k in totals},totals)
        self.assertEqual([max(x["analysis"]["ranks"][str(j)] for x in c["cases"]) for j in range(1,7)],[18,10,5,3,1,1])

    def test_scope(self):
        c=certificate(P,D);self.assertFalse(c["global_rank2_proved"])
        self.assertFalse(c["cross_projection_supply_implies_motif_mass"])
        self.assertTrue(any(x["analysis"]["counts"]["available"]>0 and x["analysis"]["counts"]["bbo"]==0 for x in c["cases"]))
        for x in c["cases"]:
            z=x["analysis"];self.assertLessEqual(len(z["strict_BBo"]),len(z["BBo"]))
            self.assertLessEqual(z["counts"]["positive"],z["counts"]["available"])

    def test_formal_ledgers(self):
        from gio_generalized_gq import balanced_ledger
        c=certificate(P,D);self.assertEqual(len(c["ledgers"]),9)
        for z in c["ledgers"]:self.assertTrue(verify_ledger(z))
        b=balanced_ledger(2,Q(3,2),Q(1,5));large=Q(128*int(b["L6"]))
        z=ledger(b,large);self.assertTrue(verify_ledger(z));self.assertGreater(int(z["L6"]),int(b["L6"]))
        self.assertLess(Q(z["rho"]),Q(b["rho"]))
        for k,v in (("L6","1"),("rho","1"),("H","1"),("r0_hex","0x1")):
            y=copy.deepcopy(z);y[k]=v
            with self.assertRaises(ValueError):verify_ledger(y)

    def test_mutations(self):
        if P is None:
            from gio_weighted_triangles import certificate as parent
            from gio_dense_neighborhood import certificate as dense
            p=parent();d=dense()
        else:
            from pathlib import Path
            p=json.loads(Path(P).read_text());d=json.loads(Path(D).read_text())
        i=next(i for i,x in enumerate(certificate(P,D)["cases"]) if x["analysis"]["counts"]["bbo"]>0)
        old=p["cases"][i];c=next(x for x in d["cases"] if all(x[k]==old[k] for k in ("kind","scheme","mask")))
        z=certificate(P,D)["cases"][i]["analysis"]
        for key in ("path3_squared","typed_upper","degenerate_exact","max_anchor"):
            y=copy.deepcopy(z);y[key]+=1
            with self.assertRaises(ValueError):verify(c,old,y)
        y=copy.deepcopy(z);y["rows"][0]["anchors"][1]=-1
        with self.assertRaises(ValueError):verify(c,old,y)

if __name__=="__main__":unittest.main()
