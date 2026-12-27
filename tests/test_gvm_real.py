"""Real GVM (Greenbone) integration tests (offline — no network calls)."""

from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import gvm_integration as gvm  # noqa: E402

_ENV_KEYS = ("GVM_HOST", "GVM_PORT", "GVM_USERNAME", "GVM_PASSWORD",
             "GVM_CERTFILE", "GVM_KEYFILE", "GVM_CAFILE",
             "GVM_ENV", "GVM_ALLOW_LIVE", "GVM_ALLOW_WRITE")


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
        info = gvm.gvm_get_info()
        self.assertTrue(info["available"])
        self.assertEqual(info["package"], "python-gvm")
        self.assertEqual(info["default_env"], "sandbox")
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(gvm, cap, None)), cap)


class GuardTests(_EnvMixin):
    def test_missing_credentials(self):
        summary = gvm.gvm_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("GVM_HOST", summary["error"])
        out = gvm.gvm_get_version()
        self.assertFalse(out["ok"])
        self.assertIn("GVM_HOST", out["error"])

    def test_production_gate(self):
        os.environ["GVM_HOST"] = "gvm.example"
        os.environ["GVM_USERNAME"] = "admin"
        os.environ["GVM_PASSWORD"] = "pw"
        os.environ["GVM_ENV"] = "production"
        summary = gvm.gvm_config_summary()
        self.assertFalse(summary["ready"])
        self.assertIn("Tier 3", summary["error"])

        os.environ["GVM_ALLOW_LIVE"] = "1"
        self.assertTrue(gvm.gvm_config_summary()["ready"])

    def test_write_gate(self):
        os.environ["GVM_HOST"] = "gvm.example"
        os.environ["GVM_USERNAME"] = "admin"
        os.environ["GVM_PASSWORD"] = "pw"
        out = gvm.gvm_start_task("task-1")
        self.assertFalse(out["ok"])
        self.assertIn("GVM_ALLOW_WRITE", out["error"])

    def test_input_guards(self):
        self.assertIn("task_id", gvm.gvm_start_task("")["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
