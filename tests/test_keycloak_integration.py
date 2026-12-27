"""Keycloak integration tests — cross-agent shared brain (Wave 9)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import keycloak_integration as kc


class KeycloakIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_keycloak_get_info(self):
        info = kc.keycloak_get_info()
        self.assertEqual(info["name"], "Keycloak")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertIn("keycloak/keycloak", info["repo"])
        self.assertTrue(isinstance(info["capabilities"], list))

    def test_keycloak_memory_add_and_search(self):
        import time
        res = kc.keycloak_memory_add(
            "Keycloak test entry " + str(time.time()),
            namespace="kc_test")
        self.assertIn("MEMORY", res)
        rows = kc.keycloak_memory_search(
            "Keycloak", namespace="kc_test", k=2)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main()
