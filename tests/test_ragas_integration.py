"""Tests for ragas integration."""

import unittest


class RagasIntegrationTests(unittest.TestCase):
    """Integration tests for Ragas."""

    def test_is_ragas_available(self):
        """Test is_ragas_available function."""
        from brain.ragas_integration import is_ragas_available
        result = is_ragas_available()
        self.assertIsInstance(result, bool)

    def test_ragas_get_info(self):
        """Test ragas_get_info function."""
        from brain.ragas_integration import ragas_get_info
        result = ragas_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
