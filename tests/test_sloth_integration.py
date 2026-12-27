"""Tests for sloth integration."""

import unittest


class SlothIntegrationTests(unittest.TestCase):
    """Integration tests for Sloth."""

    def test_is_sloth_available(self):
        """Test is_sloth_available function."""
        from brain.sloth_integration import is_sloth_available
        result = is_sloth_available()
        self.assertIsInstance(result, bool)

    def test_sloth_get_info(self):
        """Test sloth_get_info function."""
        from brain.sloth_integration import sloth_get_info
        result = sloth_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
