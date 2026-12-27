"""Tests for pyod integration."""

import unittest


class PyODIntegrationTests(unittest.TestCase):
    """Integration tests for PyOD."""

    def test_is_pyod_available(self):
        """Test is_pyod_available function."""
        from brain.pyod_integration import is_pyod_available
        result = is_pyod_available()
        self.assertIsInstance(result, bool)

    def test_pyod_get_info(self):
        """Test pyod_get_info function."""
        from brain.pyod_integration import pyod_get_info
        result = pyod_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
