"""Frozen exact W38-768 witness and strict bounded continuation."""
from tempfile import TemporaryDirectory
import unittest

from frontier_c3_w38_progressive import (frozen,extend,verify_frozen,compile_native,certificate)
from frontier_c3_w38_verifier import compile_native as compile_verify,native as verify
from frontier_c3_compressed_index import geometry_text


class FrontierC3W38Progressive(unittest.TestCase):
    def test_frozen_certificate_full_coverage(self):
        g,I=frozen()
        self.assertEqual(len(I),768)
        self.assertEqual(certificate()["base_prefix_length"],425)
        with TemporaryDirectory() as work:
            exe=compile_verify(work)
            z=verify_frozen(exe,work)
            self.assertEqual(z["checked"],(768,294528,75202816))

    def test_strict_resume_and_budget(self):
        g,I=frozen()
        with TemporaryDirectory() as work:
            exe=compile_native(work);oracle=compile_verify(work)
            z=extend(exe,g,I[:425],512,budget=200_000_000)
            self.assertEqual((z["status"],z["processed"]),("COMPLETE",512))
            self.assertEqual(z["indices"][:425],I[:425])
            # std::shuffle sequences may differ across standard libraries.
            self.assertEqual(verify(oracle,geometry_text(g,range(512)),z["indices"],work,
                                    h=4,bucket_cap=40_000,sum_cap=23_000_000)["status"],"VERIFIED")
            zero=extend(exe,g,I[:425],512,budget=0)
            self.assertEqual((zero["status"],zero["indices"],zero["next_owner"]),("UNKNOWN",I[:425],425))
            same=extend(exe,g,I[:425],425,budget=0)
            self.assertEqual((same["status"],same["indices"]),("COMPLETE",I[:425]))
            # Check resumability across a deterministic split, on the same binary.
            mid=extend(exe,g,I[:425],450,budget=200_000_000)
            self.assertEqual(mid["status"],"COMPLETE")
            end=extend(exe,g,mid["indices"],512,budget=200_000_000)
            self.assertEqual((end["status"],end["indices"]),("COMPLETE",z["indices"]))
            with self.assertRaises(ValueError):
                extend(exe,g,I[:425],424)
            with self.assertRaises(ValueError):
                extend(exe,g,I[:425]+(-1,),512)


if __name__=="__main__":
    unittest.main()
