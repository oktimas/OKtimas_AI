"""Tests for automerge integration."""

import unittest


class AutomergeIntegrationTests(unittest.TestCase):
    """Integration tests for Automerge."""

    def test_is_automerge_available(self):
        """Test is_automerge_available function."""
        from brain.automerge_integration import is_automerge_available
        result = is_automerge_available()
        self.assertIsInstance(result, bool)

    def test_automerge_get_info(self):
        """Test automerge_get_info function."""
        from brain.automerge_integration import automerge_get_info
        result = automerge_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
