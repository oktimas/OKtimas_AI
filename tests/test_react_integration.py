"""Tests for react integration."""

import unittest


class ReActIntegrationTests(unittest.TestCase):
    """Integration tests for ReAct."""

    def test_is_react_available(self):
        """Test is_react_available function."""
        from brain.react_integration import is_react_available
        result = is_react_available()
        self.assertIsInstance(result, bool)

    def test_react_get_info(self):
        """Test react_get_info function."""
        from brain.react_integration import react_get_info
        result = react_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
