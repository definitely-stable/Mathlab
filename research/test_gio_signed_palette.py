import copy
import unittest
from fractions import Fraction as Q
from gio_signed_palette import catalogue,certificate,numeric_gate,formal_ledger
from gio_signed_palette_verify import verify_catalogue,verify_case,verify_ledger
from gio_pair_pencil_balance import certificate as parent


class SignedPaletteTests(unittest.TestCase):
    def test_exact_catalogue(self):
        c=catalogue()
        self.assertEqual(verify_catalogue(c),53838)
        self.assertEqual(c["mu"]["6"],1)
        self.assertEqual(len(c["projections"]),63)
        self.assertTrue(all(x["mass"]==53838 for x in c["projections"]))

    def test_frozen_families(self):
        c=certificate();p=parent()
        self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["bindings"]) for x in c["cases"]),1859)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        for x,y in zip(c["cases"],p["cases"]):
            self.assertEqual(verify_case(x,y,c["catalogue"]),len(x["bindings"]))
        self.assertFalse(c["global_collision_freedom_equivalence"])

    def test_non_safe_boxes(self):
        c=certificate()["cases"][0]["box"]
        self.assertEqual(c["all_transversals"],51**6)
        self.assertEqual(c["valid_transversals"],51**6-53838)
        self.assertFalse(c["all_boxes_event_free"])
        self.assertEqual(sum(c["masses"]),53838)
        self.assertLess(Q(c["max_edge_fraction"]),Q(1,4))

    def test_ledger_and_gate(self):
        c=certificate();mu=c["catalogue"]["mu"]
        for z in c["formal_ledgers"]:self.assertTrue(verify_ledger(z,mu))
        z=numeric_gate(6,[(0,1,2,3,4,5)],mu)
        self.assertEqual(z["gate"],"NOT_QUALIFIED")
        self.assertEqual(z["restricted_columns"],1)
        self.assertEqual(numeric_gate(6,[],mu)["gate"],"EMPTY")
        with self.assertRaises(ValueError):numeric_gate(6,[],mu,tau=Q(1,2))

    def test_mutations(self):
        c=certificate();p=parent()
        x=copy.deepcopy(c["cases"][0]);x["bindings"][0]["permutations"][0][0]=3
        with self.assertRaises(ValueError):verify_case(x,p["cases"][0],c["catalogue"])
        x=copy.deepcopy(c["cases"][0]);x["profiles"][0]["gate"]["lift_edges"]+=1
        with self.assertRaises(ValueError):verify_case(x,p["cases"][0],c["catalogue"])
        z=copy.deepcopy(c["formal_ledgers"][0]);z["u"]="1"
        with self.assertRaises(ValueError):verify_ledger(z,c["catalogue"]["mu"])
        z=copy.deepcopy(c["catalogue"]);z["rows"][0][0]=(z["rows"][0][0]+1)%51
        with self.assertRaises(ValueError):verify_catalogue(z)


if __name__=="__main__":unittest.main()
