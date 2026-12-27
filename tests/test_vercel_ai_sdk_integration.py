"""Tests for vercel_ai_sdk integration."""

import unittest


class VercelAI_SDKIntegrationTests(unittest.TestCase):
    """Integration tests for Vercel AI SDK."""

    def test_is_vercel_ai_sdk_available(self):
        """Test is_vercel_ai_sdk_available function."""
        from brain.vercel_ai_sdk_integration import is_vercel_ai_sdk_available
        result = is_vercel_ai_sdk_available()
        self.assertIsInstance(result, bool)

    def test_vercel_ai_sdk_get_info(self):
        """Test vercel_ai_sdk_get_info function."""
        from brain.vercel_ai_sdk_integration import vercel_ai_sdk_get_info
        result = vercel_ai_sdk_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
