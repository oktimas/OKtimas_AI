"""Tests for pyrra integration."""

import unittest


class PyrraIntegrationTests(unittest.TestCase):
    """Integration tests for Pyrra."""

    def test_is_pyrra_available(self):
        """Test is_pyrra_available function."""
        from brain.pyrra_integration import is_pyrra_available
        result = is_pyrra_available()
        self.assertIsInstance(result, bool)

    def test_pyrra_get_info(self):
        """Test pyrra_get_info function."""
        from brain.pyrra_integration import pyrra_get_info
        result = pyrra_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
