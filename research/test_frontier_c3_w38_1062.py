"""Verify frozen receipt identity and exact unchanged verifier resource envelope."""
from tempfile import TemporaryDirectory
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_w38_1062 import hosted1056, advance, counts, MAX_TARGET, SUM_CAP


class FrontierC3W381062(unittest.TestCase):
    def test_receipt_and_tight_sum_bound(self):
        g,A=hosted1056()
        self.assertEqual((len(g["flags"]),len(A)),(5265,1056))
        self.assertEqual(counts(1056),(1056,557040,195706720))
        self.assertEqual(sum(counts(MAX_TARGET)),199629273)
        self.assertEqual(sum(counts(MAX_TARGET+1)),200193727)
        self.assertLessEqual(sum(counts(MAX_TARGET)),SUM_CAP)
        self.assertGreater(sum(counts(MAX_TARGET+1)),SUM_CAP)

    def test_timeout_and_partial_fail_closed(self):
        g,A=hosted1056()
        with TemporaryDirectory() as work, \
             patch("frontier_c3_w38_1062.compile_search"), \
             patch("frontier_c3_w38_1062.compile_full"), \
             patch("frontier_c3_w38_1062.verify",return_value=counts(1056)) as verifier, \
             patch("frontier_c3_w38_1062.extend",side_effect=subprocess.TimeoutExpired("search",1)) as ex:
            z=advance(work)
            self.assertEqual((z["status"],z["indices"]),("TIMEOUT_SEARCH",A))
            self.assertEqual(verifier.call_count,1)
            ex.side_effect=None
            ex.return_value=dict(status="UNKNOWN",indices=A+(0,),work=8)
            verifier.side_effect=[counts(1056),ArithmeticError("collision")]
            with self.assertRaises(ArithmeticError): advance(work)
            verifier.side_effect=None
            ex.return_value=dict(status="UNKNOWN",indices=((A[0]+1)%51,)+A[1:],work=8)
            with self.assertRaises(ArithmeticError): advance(work)
            with self.assertRaises(ValueError): advance(work,1063)


if __name__=="__main__":
    unittest.main()
