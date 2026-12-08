"""Fault controls for the durable W38 checkpoint protocol, plus real hosted CLI replay."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import frontier_c3_w38_durable as d


class FrontierC3W38Durable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.model, cls.anchor = d.frozen()

    def setUp(self):
        self.work = TemporaryDirectory()
        self.addCleanup(self.work.cleanup)
        self.path = Path(self.work.name)/"checkpoint.json"
        # Fault injection tests isolate the persistence protocol; the hosted
        # specialist experiment uses the unmocked native search and verifier.
        self.verify = self.enterContext(patch.object(d, "verify_prefix"))

    def run_search(self, target=772, **kw):
        return d.run(self.path, "search", "oracle", self.work.name, target, **kw)

    def test_segment_resume_and_exact_old_coefficients(self):
        calls = []
        def complete(exe, model, I, target, **kw):
            calls.append((len(I), target))
            return dict(status="COMPLETE", indices=I+(0,)*(target-len(I)), work=17)
        with patch.object(d, "extend", side_effect=complete):
            first = self.run_search(chunk=2, max_segments=1)
            self.assertEqual((first["status"], first["prefix_length"]), ("SEGMENT_LIMIT", 770))
            saved = d.load(self.path, self.model, self.anchor)
            self.assertEqual(saved, self.anchor+(0, 0))
            second = self.run_search(chunk=2)
            self.assertEqual((second["status"], second["prefix_length"]), ("COMPLETE", 772))
        self.assertEqual(calls, [(768, 770), (770, 772)])
        self.assertEqual(d.load(self.path, self.model, self.anchor), saved+(0, 0))
        self.assertEqual([len(c.args[2]) for c in self.verify.call_args_list], [768,770,770,772])

    def test_search_timeout_and_unknown_partial_then_resume(self):
        err = subprocess.TimeoutExpired("search", 1)
        with patch.object(d, "extend", side_effect=err):
            z = self.run_search()
        self.assertEqual((z["status"], z["prefix_length"]), ("TIMEOUT_SEARCH", 768))
        self.assertEqual(d.load(self.path, self.model, self.anchor), self.anchor)
        with patch.object(d, "extend", return_value=dict(status="UNKNOWN",
                indices=self.anchor+(3,), work=10)):
            z = self.run_search()
        self.assertEqual((z["status"], z["prefix_length"]), ("UNKNOWN",769))
        old = self.path.read_bytes()
        with patch.object(d, "extend", side_effect=err):
            z = self.run_search()
        self.assertEqual(z["prefix_length"],769)
        self.assertEqual(self.path.read_bytes(),old)

    def test_verifier_timeout_and_collision_fail_closed(self):
        self.run_search(target=768)
        old = self.path.read_bytes()
        proposal = dict(status="COMPLETE", indices=self.anchor+(1,), work=8)
        with patch.object(d, "extend", return_value=proposal):
            self.verify.side_effect = [None,subprocess.TimeoutExpired("verify",1)]
            z = self.run_search(target=769)
            self.assertEqual(z["status"],"TIMEOUT_VERIFY")
            self.assertEqual(z["prefix_length"],768)
            self.assertEqual(self.path.read_bytes(),old)
            self.verify.side_effect = [None,ArithmeticError("collision")]
            with self.assertRaises(ArithmeticError):
                self.run_search(target=769)
            self.assertEqual(self.path.read_bytes(),old)

    def test_blocked_no_skip_and_mutation_rejected(self):
        with patch.object(d, "extend", return_value=dict(status="BLOCKED",
                indices=self.anchor, work=51)):
            z = self.run_search()
        self.assertEqual((z["status"],z["prefix_length"]),("BLOCKED",768))
        old = self.path.read_bytes()
        mutated = ((self.anchor[0]+1)%51,)+self.anchor[1:]+(0,)
        with patch.object(d, "extend", return_value=dict(status="COMPLETE",indices=mutated,work=1)):
            with self.assertRaises(ArithmeticError):
                self.run_search(target=769)
        self.assertEqual(self.path.read_bytes(),old)

    def test_corruption_and_rollback_fail_closed(self):
        self.run_search(target=768)
        good = self.path.read_bytes()
        self.path.write_bytes(good.replace(b'"prefix_length":768',b'"prefix_length":769'))
        self.assertNotEqual(self.path.read_bytes(),good)
        with patch.object(d, "extend") as search:
            with self.assertRaises(ValueError):
                self.run_search()
            search.assert_not_called()
        self.path.write_bytes(d.encode(d.record(self.model,self.anchor,self.anchor+(0,))))
        with self.assertRaises(ValueError):
            self.run_search(target=768)
        # Recomputed metadata is not an independent mathematical certificate.
        self.verify.side_effect = ArithmeticError("invalid stored assignment")
        with self.assertRaises(ArithmeticError):
            self.run_search(target=769)

    def test_atomic_replace_failure_preserves_previous_bytes(self):
        self.run_search(target=768)
        old = self.path.read_bytes()
        with patch.object(d.os,"replace",side_effect=OSError("injected")):
            with self.assertRaises(OSError):
                d.atomic_write(self.path,b"new")
        self.assertEqual(self.path.read_bytes(),old)
        self.assertEqual(list(self.path.parent.glob(".checkpoint.json.*")),[])
        with patch.object(d.os,"fsync",side_effect=OSError("before replace")):
            with self.assertRaises(OSError):
                d.atomic_write(self.path,b"new")
        self.assertEqual(self.path.read_bytes(),old)

    def test_single_writer_exclusion(self):
        with d.writer_lock(self.path):
            with self.assertRaises(BlockingIOError):
                with d.writer_lock(self.path):
                    self.fail("second writer entered")



class FrontierC3W38VerificationGate(unittest.TestCase):
    def test_exact_coverage(self):
        g,I=d.frozen()
        from math import comb
        for status, counts in [("UNKNOWN",(0,0,0)),
                               ("VERIFIED",(len(I),0,0)),
                               ("COLLISION",(0,0,0))]:
            with patch.object(d,"verify",return_value=dict(status=status,checked=counts)):
                with self.assertRaises(ArithmeticError):
                    d.verify_prefix("oracle",g,I,".",1)
        counts=tuple(comb(len(I),k) for k in (1,2,3))
        with patch.object(d,"verify",return_value=dict(status="VERIFIED",checked=counts)):
            self.assertEqual(d.verify_prefix("oracle",g,I,".",1)["checked"],counts)


if __name__=="__main__":
    unittest.main()
