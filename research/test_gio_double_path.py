import copy
import json
import unittest
from gio_double_path import certificate,typed_path,parity_paths,common_pair_index
from gio_double_path_verify import verify


class DoublePathTests(unittest.TestCase):
    def test_typed_path(self):
        self.assertEqual(typed_path([(0,1),(1,2),(2,3),(3,4)]),(0,1,2,3,4))
        self.assertIsNone(typed_path([(0,1),(1,2),(2,3),(0,3)]))
        self.assertIsNone(typed_path([(0,1),(1,2),(3,4),(4,5)]))

    def test_both_diagonals_control(self):
        # Both diagonals can have common neighbors; no single diagonal
        # may be selected by syndrome alone.
        adj={};own={}
        def add(u,v,i):
            adj.setdefault(u,set()).add(v);adj.setdefault(v,set()).add(u)
            own[tuple(sorted((u,v)))]=i
        add((0,0),(2,2),0);add((1,1),(2,2),1)
        add((0,1),(2,3),2);add((1,0),(2,3),3)
        self.assertEqual(parity_paths(adj,own,(0,1),(0,1)),{(0,1),(2,3)})
        self.assertEqual(sum(common_pair_index(adj).values()),2)

    def test_parent_cases_and_full_core_separation(self):
        c=certificate()
        self.assertEqual(len(c["cases"]),9)
        parent=[x for x in c["cases"] if x["parent_bound"]]
        self.assertEqual(sum(len(x["edges"]) for x in parent),3993)
        self.assertEqual(sum(len(x["rows"]) for x in parent),15351)
        self.assertEqual(sum(sum(x["incidences"].values()) for x in parent),16830)
        mixed=c["cases"][-1]
        self.assertFalse(mixed["parent_bound"])
        self.assertTrue(any(k=="BBo_produced" and not set(e)<=set(mixed["core"]) for k,e in mixed["edges"]))
        for x in c["cases"]:
            self.assertEqual(verify(json.loads(json.dumps(x))),len(x["rows"]))

    def test_mutations(self):
        x=certificate()["cases"][0]
        for field,value in (("energy",0),("graph_sha256","x"),("physical_max_degree",0)):
            bad=copy.deepcopy(x);bad[field]=value
            with self.assertRaises(ValueError):
                verify(bad)
        for field,value in (("common",0),("completions",[]),("endpoints",[[0,0],[0,0]])):
            bad=copy.deepcopy(x);bad["rows"][0][field]=value
            with self.assertRaises(ValueError):
                verify(bad)
        bad=copy.deepcopy(x);bad["tails"][0]["BBo_moment_upper"]+=1
        with self.assertRaises(ValueError):
            verify(bad)

    def test_all_order_scope(self):
        c=certificate()
        self.assertFalse(c["container_theorem"])
        self.assertFalse(c["general_ASET_exponent"])
        for x in c["cases"]:
            for tail in x["tails"]:
                self.assertLessEqual(tail["BBo_removed"],tail["BBo_incidences"])
                self.assertLessEqual(tail["BBo_incidences"],tail["BBo_local_upper"])
                self.assertLessEqual(tail["BBo_local_upper"],tail["BBo_moment_upper"])


if __name__=="__main__":
    unittest.main()
