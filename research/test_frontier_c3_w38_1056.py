"""Frozen source identity, receipt chaining and exact resource-bound controls."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import subprocess
import unittest
from unittest.mock import patch

from frontier_c3_w38_1056 import (hosted1032, counts, digest, load_previous,
                                  advance, MAX_TARGET)
from frontier_c3_incremental import assignment_text
from frontier_c3_compressed_index import geometry_text


class FrontierC3W381056(unittest.TestCase):
    def test_frozen_receipt_and_capacity(self):
        g,A=hosted1032()
        self.assertEqual((len(g["flags"]),len(A),A[-8:]),(5265,1032,(0,)*8))
        self.assertEqual(counts(1032),(1032,531996,182651960))
        self.assertEqual(counts(MAX_TARGET),(1056,557040,195706720))
        self.assertLessEqual(sum(counts(MAX_TARGET)),200_000_000)

    def test_receipt_identity_and_restart(self):
        g,A=hosted1032()
        n=len(A)
        record=dict(indices=A,prefix_length=n,checked=counts(n),
                    anchor_assignment_sha256=digest(assignment_text(A)),
                    assignment_sha256=digest(assignment_text(A)),
                    source_sha256=digest(geometry_text(g,range(n))))
        with TemporaryDirectory() as work:
            p=Path(work)/"receipt.json"
            p.write_text(json.dumps(record))
            self.assertEqual(load_previous(p,g,A,1040),A)
            for k,v in [("assignment_sha256","bad"),("checked",[0,0,0]),
                        ("indices",((A[0]+1)%51,)+A[1:]),("prefix_length",1031),
                        ("source_sha256","bad")]:
                p.write_text(json.dumps(dict(record,**{k:v})))
                with self.assertRaises(ValueError):
                    load_previous(p,g,A,1040)

    def test_timeout_and_full_verification_gate(self):
        g,A=hosted1032()
        with TemporaryDirectory() as work, \
             patch("frontier_c3_w38_1056.compile_search"), \
             patch("frontier_c3_w38_1056.compile_full"), \
             patch("frontier_c3_w38_1056.checked",return_value=counts(1032)) as verifier, \
             patch("frontier_c3_w38_1056.extend",side_effect=subprocess.TimeoutExpired("search",1)) as ex:
            z=advance(work,1040)
            self.assertEqual((z["status"],z["indices"]),("TIMEOUT_SEARCH",A))
            self.assertEqual(verifier.call_count,1)
            ex.side_effect=None
            ex.return_value=dict(status="UNKNOWN",indices=A+(0,),work=8)
            verifier.side_effect=[counts(1032),ArithmeticError("collision")]
            with self.assertRaises(ArithmeticError):
                advance(work,1040)
            with self.assertRaises(ValueError):
                advance(work,1057)


if __name__=="__main__":
    unittest.main()
