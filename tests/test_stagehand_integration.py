"""Tests for stagehand integration."""

import unittest


class StagehandIntegrationTests(unittest.TestCase):
    """Integration tests for Stagehand."""

    def test_is_stagehand_available(self):
        """Test is_stagehand_available function."""
        from brain.stagehand_integration import is_stagehand_available
        result = is_stagehand_available()
        self.assertIsInstance(result, bool)

    def test_stagehand_get_info(self):
        """Test stagehand_get_info function."""
        from brain.stagehand_integration import stagehand_get_info
        result = stagehand_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
