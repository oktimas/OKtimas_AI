"""NeMo Guardrails integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import nemo_guardrails_integration as ng


class NeMoGuardrailsIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_nemo_guardrails_get_info(self):
        info = ng.nemo_guardrails_get_info()
        self.assertEqual(info["name"], "NeMo Guardrails")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("NVIDIA-NeMo/Guardrails", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_nemo_guardrails_memory_add_and_search(self):
        import time
        res = ng.nemo_guardrails_memory_add(
            "NeMo Guardrails test entry " + str(time.time()),
            namespace="ng_test")
        self.assertIn("MEMORY", res)
        rows = ng.nemo_guardrails_memory_search(
            "NeMo Guardrails", namespace="ng_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
