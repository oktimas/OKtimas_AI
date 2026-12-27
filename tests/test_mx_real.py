"""Real MX Platform integration tests (offline — no network calls).

Covers:
* official SDK metadata (MIT, mx-platform-python, hosts)
* sandbox default host + credential guard
* production Tier 3 gate + write gate
* empty-input guards + capability surface
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import mx_integration as mx  # noqa: E402

_ENV_KEYS = ("MX_CLIENT_ID", "MX_API_KEY", "MX_ENV", "MX_ALLOW_LIVE", "MX_ALLOW_WRITE")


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
        info = mx.mx_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["package"], "mx-platform-python")
        self.assertEqual(info["default_env"], "sandbox")
        self.assertEqual(info["hosts"]["sandbox"], "https://int-api.mx.com")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(mx, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = mx.mx_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("MX_CLIENT_ID", summary["error"])
        out = mx.mx_list_users()
        self.assertFalse(out["ok"])
        self.assertIn("MX_CLIENT_ID", out["error"])

    def test_sandbox_default_host(self):
        summary = mx.mx_config_summary()
        self.assertEqual(summary["env"], "sandbox")
        self.assertEqual(summary["host"], "https://int-api.mx.com")

    def test_production_gate(self):
        os.environ["MX_CLIENT_ID"] = "cid"
        os.environ["MX_API_KEY"] = "key"
        os.environ["MX_ENV"] = "production"
        summary = mx.mx_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["MX_ALLOW_LIVE"] = "1"
        summary = mx.mx_config_summary()
        self.assertTrue(summary["ready"])
        self.assertEqual(summary["host"], "https://api.mx.com")

    def test_write_gate(self):
        os.environ["MX_CLIENT_ID"] = "cid"
        os.environ["MX_API_KEY"] = "key"
        out = mx.mx_create_user("user@example.com")
        self.assertFalse(out["ok"])
        self.assertIn("MX_ALLOW_WRITE", out["error"])

    def test_empty_inputs(self):
        for out in (mx.mx_read_user(""), mx.mx_list_members(""),
                    mx.mx_list_accounts(""), mx.mx_list_transactions("")):
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
