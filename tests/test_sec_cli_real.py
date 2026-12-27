"""Real security CLI toolchain tests (offline — fake binaries, no network).

Uses SEC_CLI_BIN_DIR pointing at a temp dir with .cmd shims so the real
subprocess plumbing is exercised without any real tool installed.
"""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from brain import sec_cli_integration as sc  # noqa: E402


def _write_shim(directory: str, name: str, body: str = "") -> None:
    path = os.path.join(directory, name + ".cmd")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("@echo off\r\n")
        fh.write(body or ("echo fake-" + name + " %*\r\n"))
        fh.write("exit /b 0\r\n")


class _ShimMixin(unittest.TestCase):
    def setUp(self):
        self._saved = {k: os.environ.get(k) for k in ("SEC_CLI_BIN_DIR", "SEC_ALLOW_NETWORK")}
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        os.environ["SEC_CLI_BIN_DIR"] = self.tmp.name
        os.environ.pop("SEC_ALLOW_NETWORK", None)
        for name in ("yara", "trivy", "nuclei", "osqueryi", "gitleaks"):
            _write_shim(self.tmp.name, name)

    def tearDown(self):
        for key, value in self._saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


class CatalogTests(_ShimMixin):
    def test_catalog_and_availability(self):
        cat = sc.sec_cli_catalog()
        self.assertTrue(cat["ok"])
        self.assertGreaterEqual(cat["count"], 25)
        self.assertTrue(sc.is_sec_cli_available("yara"))
        self.assertTrue(sc.is_sec_cli_available("trivy"))
        self.assertFalse(sc.is_sec_cli_available("ghidra"))

    def test_info_shape(self):
        info = sc.sec_cli_get_info()
        self.assertTrue(info["available"])
        self.assertIn("yara", info["available_tools"])
        for cap in info["capabilities"]:
            self.assertTrue(callable(getattr(sc, cap, None)), cap)


class RunTests(_ShimMixin):
    def test_run_yara(self):
        out = sc.sec_cli_run("yara", ["-r", "rules", "target"])
        self.assertTrue(out["ok"], out)
        self.assertIn("fake-yara", out["stdout"])
        self.assertIn("-r rules target", out["stdout"])

    def test_wrapper_yara_scan(self):
        out = sc.yara_scan("rules", "samples", recursive=True)
        self.assertTrue(out["ok"], out)
        self.assertIn("-r rules samples", out["stdout"])

    def test_wrapper_trivy_scan(self):
        out = sc.trivy_scan("target", "fs")
        self.assertTrue(out["ok"], out)
        self.assertIn("fs --format json", out["stdout"])

    def test_unknown_tool(self):
        out = sc.sec_cli_run("nope", [])
        self.assertFalse(out["ok"])
        self.assertIn("unknown tool", out["error"])

    def test_missing_binary(self):
        out = sc.sec_cli_run("ghidra", [])
        self.assertFalse(out["ok"])
        self.assertIn("binary not found", out["error"])


class NetworkGateTests(_ShimMixin):
    def test_network_tool_refused_by_default(self):
        out = sc.sec_cli_run("nuclei", ["-u", "https://example.com"])
        self.assertFalse(out["ok"])
        self.assertTrue(out.get("network"))
        self.assertIn("SEC_ALLOW_NETWORK", out["error"])

    def test_network_tool_allowed_explicitly(self):
        out = sc.sec_cli_run("nuclei", ["-u", "https://example.com"], allow_network=True)
        self.assertTrue(out["ok"], out)
        self.assertIn("fake-nuclei", out["stdout"])

    def test_network_tool_env_gate(self):
        os.environ["SEC_ALLOW_NETWORK"] = "1"
        out = sc.nuclei_scan("https://example.com")
        self.assertTrue(out["ok"], out)

    def test_offline_osquery_wrapper(self):
        out = sc.osquery_query("select 1")
        self.assertTrue(out["ok"], out)
        self.assertIn("--json", out["stdout"])
        self.assertIn("select 1", out["stdout"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
