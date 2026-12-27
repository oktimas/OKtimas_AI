"""Tests for langflow integration."""

import unittest


class LangflowIntegrationTests(unittest.TestCase):
    """Integration tests for Langflow."""

    def test_is_langflow_available(self):
        """Test is_langflow_available function."""
        from brain.langflow_integration import is_langflow_available
        result = is_langflow_available()
        self.assertIsInstance(result, bool)

    def test_langflow_get_info(self):
        """Test langflow_get_info function."""
        from brain.langflow_integration import langflow_get_info
        result = langflow_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
