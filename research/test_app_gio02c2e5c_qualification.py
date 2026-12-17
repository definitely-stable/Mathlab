"""The K6 qualification receipt must reject missing or altered evidence."""
import copy
import json
import tempfile
import unittest
from pathlib import Path

from app_gio02c2e5c_benchmark import cases,report
from app_gio02c2e5c_aggregate import combine,validate_case,plain,PREFLIGHT


class K6QualificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.name="same_capacity_churn"
        cls.setup,cls.trace=next((s,t) for n,s,t in cases() if n==cls.name)
        cls.head="a"*40
        cls.report=plain(report(cls.name,cls.head))

    def test_exact_receipt(self):
        c=self.report["cases"][self.name]
        self.assertEqual(validate_case(self.name,c,self.setup,self.trace),PREFLIGHT[self.name])

    def test_corrupted_ledger_or_timing_rejected(self):
        for kind in ("ledger","row","timing","method","trace"):
            c=copy.deepcopy(self.report["cases"][self.name])
            if kind=="ledger":
                c["evidence"]["mask"]["records"][1]["work"]["lookups"]+=1
            elif kind=="row":
                c["reference_rows"][1]["preserved"]+=1
            elif kind=="timing":
                c["summary"]["mask"]["update_p50_ns"]+=1
            elif kind=="method":
                del c["evidence"]["generic"]
            else:
                c["trace"].pop()
            with self.subTest(kind=kind),self.assertRaises(AssertionError):
                validate_case(self.name,c,self.setup,self.trace)

    def test_incomplete_duplicate_and_wrong_head_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"case.json"
            p.write_text(json.dumps(self.report))
            for paths,head in (([p],self.head),([p,p],self.head),([p],"b"*40)):
                with self.assertRaises(AssertionError):
                    combine(paths,head)

    def test_unknown_case_rejected(self):
        with self.assertRaises(ValueError):
            report("not_a_real_case",self.head)


if __name__=="__main__":
    unittest.main()
