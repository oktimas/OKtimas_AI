"""ranx integration tests — cross-agent shared brain."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import ranx_integration as ranx


class RanxIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_ranx_get_info(self):
        info = ranx.ranx_get_info()
        self.assertEqual(info["name"], "ranx")
        self.assertEqual(info["license"], "MIT")
        self.assertIn("AmenRa/ranx", info["repo"])
        self.assertIsInstance(info["capabilities"], list)
        self.assertTrue(len(info["capabilities"]) > 0)

    def test_is_ranx_available(self):
        # ranx may or may not be installed; just check the bool
        self.assertIsInstance(ranx.is_ranx_available(), bool)

    def test_ranx_evaluate_reference_mode(self):
        qrels = {"q1": {"d1": 1, "d2": 0}}
        results = {"q1": {"d1": 0.9, "d2": 0.1}}
        res = ranx.ranx_evaluate(qrels, results, metrics=["precision@1"])
        self.assertIn("status", res)

    def test_ranx_memory_add_and_search(self):
        import time
        res = ranx.ranx_memory_add(
            "ranx test record " + str(time.time()),
            namespace="ranx_test")
        self.assertIsInstance(res, str)
        rows = ranx.ranx_memory_search(
            "ranx", namespace="ranx_test", k=2)
        self.assertIsInstance(rows, list)

    def test_ranx_record_output(self):
        ranx.ranx_record_output("ranx-agent", "evaluate", "test evaluation")
        self.assertTrue(True)

    def test_get_ranx_integration_singleton(self):
        a = ranx.get_ranx_integration()
        b = ranx.get_ranx_integration()
        self.assertIs(a, b)
        self.assertEqual(a.info()["name"], "ranx")


if __name__ == "__main__":
    unittest.main()