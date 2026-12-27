"""Real OpenSanctions integration tests (offline — no network calls).

Covers:
* metadata truth (MIT code / CC BY-NC 4.0 data)
* credential / production gates
* offline screening (Jaccard token match) + threshold
* input guards
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import opensanctions_integration as osn  # noqa: E402

_ENV_KEYS = ("OPENSANCTIONS_API_KEY", "OPENSANCTIONS_ENV",
             "OPENSANCTIONS_ALLOW_LIVE", "OPENSANCTIONS_API_URL")


class _EnvMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {key: os.environ.get(key) for key in _ENV_KEYS}
        for key in _ENV_KEYS:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class InfoTests(unittest.TestCase):
    def test_metadata(self):
        info = osn.opensanctions_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["api_base"], "https://api.opensanctions.org")
        self.assertIn("CC BY-NC", info["data_license"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(osn, cap, None)), cap)


class ScreenTests(unittest.TestCase):
    def test_screen_hits(self):
        entities = [
            {"id": "Q1", "caption": "Vladimir Putin", "schema": "Person"},
            {"id": "Q2", "caption": "Random Person", "schema": "Person"},
        ]
        out = osn.opensanctions_screen("Vladimir Putin", entities)
        self.assertTrue(out["ok"])
        self.assertEqual(out["match_count"], 1)
        self.assertEqual(out["hits"][0]["id"], "Q1")
        self.assertEqual(out["hits"][0]["score"], 1.0)

    def test_screen_threshold(self):
        entities = [{"id": "Q1", "caption": "Vladimir Vladimirovich Putin"}]
        loose = osn.opensanctions_screen("Vladimir Putin", entities, threshold=0.3)
        strict = osn.opensanctions_screen("Vladimir Putin", entities, threshold=0.9)
        self.assertGreaterEqual(loose["match_count"], 1)
        self.assertEqual(strict["match_count"], 0)

    def test_screen_empty_name(self):
        self.assertFalse(osn.opensanctions_screen("", [])["ok"])


class GuardTests(_EnvMixin):
    def test_missing_key(self):
        summary = osn.opensanctions_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("OPENSANCTIONS_API_KEY", summary["error"])
        out = osn.opensanctions_search("putin")
        self.assertFalse(out["ok"])
        self.assertIn("OPENSANCTIONS_API_KEY", out["error"])

    def test_production_gate(self):
        os.environ["OPENSANCTIONS_API_KEY"] = "key"
        os.environ["OPENSANCTIONS_ENV"] = "production"
        summary = osn.opensanctions_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["OPENSANCTIONS_ALLOW_LIVE"] = "1"
        self.assertTrue(osn.opensanctions_config_summary()["ready"])

    def test_input_guards(self):
        self.assertIn("query", osn.opensanctions_search("")["error"])
        self.assertIn("queries", osn.opensanctions_match({})["error"])
        self.assertIn("entity_id", osn.opensanctions_get_entity("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
