"""Wave-6A coding-agents tests — smolagents live layer."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain.smolagents_layer import is_smol_live, smol_live_run


class SmolLiveTests(unittest.TestCase):
    def test_package_present(self):
        self.assertTrue(is_smol_live())

    def test_live_run_graceful(self):
        # LLM7 keyless (can be slow/rate-limited — never crash)
        out = smol_live_run("Say OK")
        self.assertTrue(out.startswith(("⚡", "❌")))


if __name__ == "__main__":
    unittest.main()
