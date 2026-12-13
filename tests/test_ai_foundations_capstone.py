"""Independent CPU-only capstone contracts and holdout discipline."""
import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PROJECT=ROOT/"courses/ai-foundations/projects/regression"
SPEC=importlib.util.spec_from_file_location("capstone",PROJECT/"reference.py")
cap=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(cap)

class RegressionCapstoneTests(unittest.TestCase):
    def test_fit_and_baseline(self):
        w,b=cap.fit([(0,1),(1,3),(2,5)],0)
        self.assertAlmostEqual(w,2)
        self.assertAlmostEqual(b,1)
        self.assertAlmostEqual(cap.mse([(3,7)],w,b),0)
        self.assertLess(abs(cap.fit([(0,1),(1,3),(2,5)],1)[0]),2)
        self.assertEqual(cap.fit([(2,3),(2,5)],0),(0,4))

    def test_invalid_inputs(self):
        for rows,lam in [([],0), ([(0,1)],-1), ([(0,float("nan"))],0)]:
            with self.assertRaises(ValueError): cap.fit(rows,lam)
        with self.assertRaises(ValueError): cap.mse([],0,0)

    def test_selection_does_not_use_holdout(self):
        train=[(0,1),(1,3),(2,5)]
        validation=[(3,7),(4,9)]
        a=cap.evaluate(train,validation,[(5,11)],[0,1])
        b=cap.evaluate(train,validation,[(5,-99)],[0,1])
        self.assertEqual(a["selected_lambda"],0)
        self.assertEqual(a["selected_lambda"],b["selected_lambda"])
        self.assertEqual(a["model"],b["model"])
        self.assertNotEqual(a["test_mse"],b["test_mse"])

    def test_cli_reproducible(self):
        cmd=[sys.executable,"-S",str(PROJECT/"reference.py")]
        a=subprocess.check_output(cmd,text=True,timeout=10)
        self.assertEqual(a,subprocess.check_output(cmd,text=True,timeout=10))
        report=json.loads(a)
        self.assertEqual(report["data_kind"],"synthetic")
        self.assertEqual(report["split_counts"],{"train":8,"validation":3,"test":3})
        self.assertLess(report["test_mse"],report["baseline_test_mse"])
        self.assertTrue((PROJECT/"starter.py").is_file())
        self.assertTrue((PROJECT/"README.md").is_file())

if __name__=="__main__":
    unittest.main()
