"""Real Plaid integration tests (offline — no network calls).

Covers:
* MIT license / repo / package metadata truth
* credential guard (missing env => clean refusal, never raises)
* production Tier 3 gate (OKTIMAS_ALLOW_LIVE_PLAID)
* sandbox is the default host
* empty-token inputs rejected before any client call
* memory helpers stay backward compatible
"""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import plaid_integration as pl  # noqa: E402

_ENV_KEYS = ("PLAID_CLIENT_ID", "PLAID_SECRET", "PLAID_ENV", "OKTIMAS_ALLOW_LIVE_PLAID")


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
    def test_license_and_repo_are_truthful(self):
        info = pl.plaid_get_info()
        self.assertEqual(info["license"], "MIT")
        self.assertEqual(info["repo"], "https://github.com/plaid/plaid-python")
        self.assertEqual(info["package"], "plaid-python")
        self.assertEqual(info["default_env"], "sandbox")
        self.assertTrue(info["available"], "plaid-python should be installed in this environment")

    def test_capabilities_are_callable(self):
        info = pl.plaid_get_info()
        for name in info["capabilities"]:
            self.assertTrue(callable(getattr(pl, name, None)), name)

    def test_env_required(self):
        self.assertEqual(pl.plaid_get_info()["env_required"],
                         ["PLAID_CLIENT_ID", "PLAID_SECRET", "PLAID_ENV"])


class GuardTests(_EnvMixin):
    def test_missing_credentials_refused(self):
        summary = pl.plaid_config_summary()
        self.assertFalse(summary["ok"])
        self.assertIn("PLAID_CLIENT_ID", summary["error"])

        out = pl.plaid_create_link_token(user_id="u1")
        self.assertFalse(out["ok"])
        self.assertIn("credentials", out["error"])

    def test_production_requires_live_gate(self):
        os.environ["PLAID_CLIENT_ID"] = "test-id"
        os.environ["PLAID_SECRET"] = "test-secret"
        os.environ["PLAID_ENV"] = "production"

        summary = pl.plaid_config_summary()
        self.assertFalse(summary["ok"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["OKTIMAS_ALLOW_LIVE_PLAID"] = "1"
        summary = pl.plaid_config_summary()
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["env"], "production")
        self.assertEqual(summary["host"], "https://production.plaid.com")

    def test_sandbox_is_default(self):
        os.environ["PLAID_CLIENT_ID"] = "test-id"
        os.environ["PLAID_SECRET"] = "test-secret"
        summary = pl.plaid_config_summary()
        self.assertTrue(summary["ok"])
        self.assertEqual(summary["env"], "sandbox")
        self.assertEqual(summary["host"], "https://sandbox.plaid.com")

    def test_bad_env_value_refused(self):
        os.environ["PLAID_CLIENT_ID"] = "test-id"
        os.environ["PLAID_SECRET"] = "test-secret"
        os.environ["PLAID_ENV"] = "staging"
        self.assertFalse(pl.plaid_config_summary()["ok"])


class InputGuardTests(_EnvMixin):
    def test_empty_tokens_are_rejected_without_client(self):
        cases = [
            pl.plaid_exchange_public_token(""),
            pl.plaid_item_remove(""),
            pl.plaid_get_accounts(""),
            pl.plaid_get_balance(""),
            pl.plaid_get_identity(""),
            pl.plaid_sync_transactions(""),
            pl.plaid_get_webhook_verification_key(""),
        ]
        for out in cases:
            self.assertFalse(out["ok"])
            self.assertIn("required", out["error"])


class MemoryTests(unittest.TestCase):
    def test_memory_roundtrip(self):
        marker = "plaid-real-test-marker-20261210"
        written = pl.plaid_memory_add(marker, namespace="plaid_test")
        self.assertIsInstance(written, str)
        rows = pl.plaid_memory_search(marker, namespace="plaid_test", k=3)
        self.assertIsInstance(rows, list)


if __name__ == "__main__":
    unittest.main(verbosity=2)
