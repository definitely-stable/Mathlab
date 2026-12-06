"""Pair-only equivalence, exact witness and bounded native replay falsifiers."""
from hashlib import sha256
from itertools import combinations
from math import comb
from tempfile import TemporaryDirectory
import subprocess
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import Prefix, certificate as prior_certificate, assignment_text, native_verify
from frontier_c3_compressed_index import (PairPrefix,geometry_text,w38_model,certificate,
    compile_native,native_search,verify_w38_prefix)


class FrontierC3Compressed(unittest.TestCase):
    def test_pair_only_vs_stored_triples(self):
        for kind in ("W32","W33"):
            g=model(kind,"correlated")
            n=16
            rows=geometry_text(g,range(n)).splitlines()
            dim=int(rows[0].split()[1])
            S=[tuple(map(int,row.split())) for row in rows[1:]]
            A=Prefix(dim);B=PairPrefix(dim)
            for i,s in enumerate(S):
                good=[]
                for p in palette():
                    a=A.candidate(i,s,p);b=B.candidate(i,s,p)
                    self.assertEqual(a["accepted"],b["accepted"])
                    if b["accepted"]:
                        good.append(p)
                    else:
                        x=[0]*dim
                        for c,v in zip(s,p):
                            x[c]=v
                        def literal(ids):
                            return tuple(sum((x if j==i else B.columns[j])[c] for j in ids)%5
                                         for c in range(dim))
                        self.assertEqual(literal(b["old"]),literal(b["new"]))
                        self.assertEqual(len(set(b["old"])),b["order"])
                        self.assertIn(i,b["new"]);self.assertNotIn(i,b["old"])
                if good:
                    self.assertTrue(A.append(i,s,good[0])["accepted"])
                    self.assertTrue(B.append(i,s,good[0])["accepted"])
                self.assertEqual(len(B.pairs),comb(len(B.columns),2))
                for t,ids in A.index[3].items():
                    self.assertEqual(B.triple(t),ids)

    def test_value_postings_and_distinctness(self):
        x=PairPrefix(16)
        p=(1,1,1,1)
        for i in range(3):
            self.assertTrue(x.append(i,tuple(range(4*i,4*i+4)),p)["accepted"])
        t=(1,)*12+(0,)*4
        self.assertEqual(x.triple(t),(0,1,2))
        # Two copies of owner 0 plus owner 1: weight 8, checksum 2,
        # pair lookup could produce a repeated owner if not checked.
        repeated=(2,)*4+(1,)*4+(0,)*8
        self.assertIsNone(x.triple(repeated))
        impossible=(1,)*8+(2,)*2+(0,)*6
        self.assertIsNone(x.triple(impossible))
        with self.assertRaises(ValueError):
            x.triple((5,)*16)

    def test_native_full_replay_and_w38_prefix(self):
        c=certificate()
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for f in prior_certificate()["fixtures"]:
                g=model(f["kind"],"correlated")
                geo=geometry_text(g)
                n=len(g["flags"])
                self.assertEqual(sha256(geo.encode("ascii")).hexdigest(),f["source_sha256"])
                z=native_search(exe["search"],geo)
                self.assertEqual((z["status"],z["processed"],z["accepted"]),("COMPLETE",n,n))
                self.assertEqual(z["pair_keys"],comb(n,2))
                # Replay may have a different std::shuffle order across platforms.
                # Independently verify all sums, not only a digest comparison.
                self.assertEqual(native_verify(exe["verify"],geo,z["indices"],work),tuple(comb(n,k) for k in range(4)))
            g=w38_model()
            self.assertEqual((len(g["flags"]),g["aP"],g["aL"]),(5265,35,35))
            self.assertEqual(verify_w38_prefix(exe["verify"],work),(1,425,90100,12704100))
            geo=geometry_text(g,range(425))
            z=native_search(exe["search"],geo)
            self.assertEqual((z["status"],z["accepted"]),("COMPLETE",425))
            self.assertEqual(native_verify(exe["verify"],geo,z["indices"],work),(1,425,90100,12704100))
            short=native_search(exe["search"],geo,0)
            self.assertEqual((short["status"],short["processed"],short["accepted"]),("BUDGET_EXCEEDED",1,1))
            self.assertEqual(short["indices"][1:],(-1,)*424)
            with self.assertRaises(subprocess.CalledProcessError):
                native_search(exe["search"],"2 8\n0 1 2 3\n0 1 2 3\n")
            with self.assertRaises(ValueError):
                native_search(exe["search"],geo,-1)


if __name__=="__main__":
    unittest.main()
