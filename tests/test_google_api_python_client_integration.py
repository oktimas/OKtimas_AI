"""Tests for google_api_python_client integration."""

import unittest


class GoogleAPIPythonClientIntegrationTests(unittest.TestCase):
    """Integration tests for Google API Python Client."""

    def test_is_google_api_python_client_available(self):
        from brain.google_api_python_client_integration import (
            is_google_api_python_client_available,
        )
        self.assertIsInstance(is_google_api_python_client_available(), bool)

    def test_google_api_python_client_get_info(self):
        from brain.google_api_python_client_integration import (
            google_api_python_client_get_info,
        )
        info = google_api_python_client_get_info()
        self.assertIsInstance(info, dict)
        self.assertEqual(info["name"], "Google API Python Client")
        self.assertIn("services", info)

    def test_build_returns_none_without_credentials(self):
        from brain.google_api_python_client_integration import (
            google_api_python_client_build,
        )
        # credentials=None must never raise, just return None
        self.assertIsNone(google_api_python_client_build("drive", "v3", credentials=None))

    def test_build_rejects_unknown_service(self):
        from brain.google_api_python_client_integration import (
            google_api_python_client_build,
        )
        self.assertIsNone(
            google_api_python_client_build("not_a_service", "v1", credentials=object())
        )

    def test_memory_add_and_search(self):
        from brain.google_api_python_client_integration import (
            google_api_python_client_memory_add,
            google_api_python_client_memory_search,
        )
        self.assertIsInstance(
            google_api_python_client_memory_add("drive note", "gapc_test"), str
        )
        self.assertIsInstance(
            google_api_python_client_memory_search("drive", "gapc_test"), list
        )


if __name__ == "__main__":
    unittest.main()