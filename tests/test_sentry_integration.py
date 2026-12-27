"""Tests for sentry integration."""

import unittest


class SentryIntegrationTests(unittest.TestCase):
    """Integration tests for Sentry."""

    def test_is_sentry_available(self):
        """Test is_sentry_available function."""
        from brain.sentry_integration import is_sentry_available
        result = is_sentry_available()
        self.assertIsInstance(result, bool)

    def test_sentry_get_info(self):
        """Test sentry_get_info function."""
        from brain.sentry_integration import sentry_get_info
        result = sentry_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
