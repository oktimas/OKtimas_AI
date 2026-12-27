"""Tests for deepeval integration."""

import unittest


class DeepEvalIntegrationTests(unittest.TestCase):
    """Integration tests for DeepEval."""

    def test_is_deepeval_available(self):
        from brain.deepeval_integration import is_deepeval_available
        self.assertIsInstance(is_deepeval_available(), bool)

    def test_deepeval_get_info(self):
        from brain.deepeval_integration import deepeval_get_info
        info = deepeval_get_info()
        self.assertIsInstance(info, dict)
        self.assertIn("name", info)

    def test_deepeval_memory_add_and_search(self):
        from brain.deepeval_integration import (
            deepeval_memory_add,
            deepeval_memory_search,
        )
        self.assertIsInstance(deepeval_memory_add("eval note", "deepeval_test"), str)
        self.assertIsInstance(deepeval_memory_search("eval", "deepeval_test"), list)


if __name__ == "__main__":
    unittest.main()