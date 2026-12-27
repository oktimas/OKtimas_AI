"""Tests for jaeger integration."""

import unittest


class JaegerIntegrationTests(unittest.TestCase):
    """Integration tests for Jaeger."""

    def test_is_jaeger_available(self):
        """Test is_jaeger_available function."""
        from brain.jaeger_integration import is_jaeger_available
        result = is_jaeger_available()
        self.assertIsInstance(result, bool)

    def test_jaeger_get_info(self):
        """Test jaeger_get_info function."""
        from brain.jaeger_integration import jaeger_get_info
        result = jaeger_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
