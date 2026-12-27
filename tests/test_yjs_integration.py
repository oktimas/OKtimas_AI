"""Tests for yjs integration."""

import unittest


class YJSIntegrationTests(unittest.TestCase):
    """Integration tests for Yjs."""

    def test_is_yjs_available(self):
        """Test is_yjs_available function."""
        from brain.yjs_integration import is_yjs_available
        result = is_yjs_available()
        self.assertIsInstance(result, bool)

    def test_yjs_get_info(self):
        """Test yjs_get_info function."""
        from brain.yjs_integration import yjs_get_info
        result = yjs_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
