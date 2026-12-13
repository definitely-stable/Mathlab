import copy
import unittest
from gio_triple_contexts import certificate,triple_roles,block_control,upper_bounds,CLASSES
from gio_triple_contexts_verify import verify


class TripleContextTests(unittest.TestCase):
    def test_role_partitions(self):
        from collections import Counter
        self.assertEqual(Counter(k for T,k in triple_roles(tuple(range(6)),None,None)),
                         {k:v for k,v in CLASSES.items() if k.startswith("D6")})
        self.assertEqual(Counter(k for T,k in triple_roles(None,(0,1,2),(3,4,5))),
                         {k:v for k,v in CLASSES.items() if k.startswith("BBo")})

    def test_abstract_rank3_obstruction(self):
        for r in (2,3,4):
            c=block_control(r)
            self.assertEqual(c["edges"],r**6)
            self.assertEqual(c["maxima"]["3"],r*r)
            self.assertEqual(c["maxima"]["4"],1)
            self.assertGreaterEqual(2*c["retained_lower"],r**6)
        with self.assertRaises(ValueError):block_control(1)

    def test_exact_fixtures(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),9)
        self.assertEqual(sum(len(x["edges"]) for x in c["cases"]),4082)
        self.assertEqual(sum(sum(x["mass"].values()) for x in c["cases"]),81640)
        self.assertFalse(c["uniform_subquadratic_rank3"])
        for x in c["cases"]:
            self.assertEqual(verify(x),len(x["rows"]))
            for row in x["rows"]:
                if tuple(row["syndrome"]) not in ((2,2),(2,4),(4,2)):
                    self.assertFalse(set(row["classes"])&{"D6_path3","BBo_anchor3","BBo_adjacent_outer"})

    def test_mutations(self):
        x=certificate()["cases"][0]
        for key,val in (("syndrome",[0,0]),("completions",[]),("context","bogus"),("raw_candidates",-1)):
            y=copy.deepcopy(x);y["rows"][0][key]=val
            with self.assertRaises(ValueError):verify(y)
        y=copy.deepcopy(x);y["physical_degree"]+=1
        with self.assertRaises(ValueError):verify(y)

    def test_role_envelopes(self):
        for s,t,D in ((2,4,13),(4,2,13),(3,3,17)):
            b=upper_bounds(s,t,D)
            self.assertEqual(b["D6_path3"],D**2)
            self.assertEqual(b["BBo_anchor3"],2*D**2)
            self.assertEqual(b["BBo_adjacent_middle"],192*max(s,t))


if __name__=="__main__":
    unittest.main()
