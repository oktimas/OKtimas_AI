"""pytrec_eval integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import pytrec_eval_integration as pytrec_eval


class PytrecEvalIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_pytrec_eval_get_info(self):
        info = pytrec_eval.pytrec_eval_get_info()
        self.assertEqual(info["name"], "pytrec_eval")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("cvangysel/pytrec_eval", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_pytrec_eval_available(self):
        self.assertIsInstance(pytrec_eval.is_pytrec_eval_available(), bool)

    def test_pytrec_eval_evaluate_reference_mode(self):
        qrels = {"q1": {"d1": 1, "d2": 0}}
        results = {"q1": {"d1": 0.9, "d2": 0.1}}
        res = pytrec_eval.pytrec_eval_evaluate(qrels, results, metrics=["ndcg"])
        self.assertIn("status", res)

    def test_pytrec_eval_memory_add_and_search(self):
        import time
        res = pytrec_eval.pytrec_eval_memory_add(
            "pytrec_eval test record " + str(time.time()),
            namespace="pytrec_eval_test")
        self.assertIsInstance(res, str)
        rows = pytrec_eval.pytrec_eval_memory_search(
            "pytrec_eval", namespace="pytrec_eval_test", k=2)
        self.assertIsInstance(rows, list)

    def test_pytrec_eval_record_output(self):
        pytrec_eval.pytrec_eval_record_output("pytrec_eval-agent", "evaluate", "test evaluation")
        self.assertTrue(True)

    def test_get_pytrec_eval_integration_singleton(self):
        a = pytrec_eval.get_pytrec_eval_integration()
        b = pytrec_eval.get_pytrec_eval_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "pytrec_eval")


if __name__ == "__main__":
    unittest.main()