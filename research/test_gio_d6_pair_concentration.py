import copy
import unittest
from gio_d6_pair_concentration import certificate,caps
from gio_d6_pair_concentration_verify import verify,verify_clone


class D6PairTests(unittest.TestCase):
    def test_exact_fixtures(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(verify(x) for x in c["cases"]),2223)
        self.assertEqual(sum(sum(x["role_mass"].values()) for x in c["cases"]),33345)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        for x in c["cases"]:
            for a,b in zip(x["receipts"],x["receipts"][1:]):
                self.assertLessEqual({tuple(e) for e in a["retained"]},{tuple(e) for e in b["retained"]})
        self.assertFalse(c["uniform_subquadratic_rank2"])

    def test_clone_controls(self):
        controls=certificate()["clone_controls"]
        self.assertEqual(len(controls),4)
        for x in controls:
            self.assertEqual(verify_clone(x),x["cycles"])
            self.assertGreaterEqual(2*x["retained_lower"],x["cycles"])
            self.assertEqual(x["rank_max"]["5"],1)

    def test_caps(self):
        self.assertEqual(caps(10,3,4,5),dict(adjacent=5,distance2=128,opposite=144,rank3=212,rank4=18,rank5=1))

    def test_mutations(self):
        c=certificate();x=c["cases"][0]
        for key in ("A2","A4","U3"):
            y=copy.deepcopy(x);y["energy"][key]+=1
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["pairs"][0]["roles"]["adjacent"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["receipts"][0]["bad"]["2"]+=1
        with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(c["clone_controls"][0]);y["blocker_pairs"]-=1
        with self.assertRaises(ValueError):verify_clone(y)


if __name__=="__main__":unittest.main()
