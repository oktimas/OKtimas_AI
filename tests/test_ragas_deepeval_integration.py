"""Tests for ragas_deepeval integration."""

import unittest


class RagasDeepevalIntegrationTests(unittest.TestCase):
    """Integration tests for Ragas Deepeval."""

    def test_is_ragas_deepeval_available(self):
        """Test is_ragas_deepeval_available function."""
        from brain.ragas_deepeval_integration import is_ragas_deepeval_available
        result = is_ragas_deepeval_available()
        self.assertIsInstance(result, bool)

    def test_ragas_deepeval_get_info(self):
        """Test ragas_deepeval_get_info function."""
        from brain.ragas_deepeval_integration import ragas_deepeval_get_info
        result = ragas_deepeval_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
