"""Tests for milvus integration."""

import unittest


class MilvusIntegrationTests(unittest.TestCase):
    """Integration tests for Milvus."""

    def test_is_milvus_available(self):
        """Test is_milvus_available function."""
        from brain.milvus_integration import is_milvus_available
        result = is_milvus_available()
        self.assertIsInstance(result, bool)

    def test_milvus_get_info(self):
        """Test milvus_get_info function."""
        from brain.milvus_integration import milvus_get_info
        result = milvus_get_info()
        self.assertIsInstance(result, dict)


if __name__ == "__main__":
    unittest.main()
