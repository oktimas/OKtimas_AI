"""E2B-style sandbox layer tests."""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import sandbox_layer as sb


class SandboxGuardTests(unittest.TestCase):
    def test_blocks_os_import(self):
        ok, reason = sb.check_code("import os\nos.listdir()")
        self.assertFalse(ok)
        self.assertIn("os", reason)

    def test_blocks_subprocess_and_network(self):
        for code in ("import subprocess", "import requests",
                     "import socket", "__import__('os')", "eval('2+2')",
                     "import shutil"):
            ok, _ = sb.check_code(code)
            self.assertFalse(ok, code)

    def test_blocks_absolute_open(self):
        ok, _ = sb.check_code("open('/etc/passwd')")
        self.assertFalse(ok)

    def test_allows_safe_code(self):
        ok, reason = sb.check_code("print(2+2)\nx = [1,2,3]\nprint(sum(x))")
        self.assertTrue(ok, reason)


class SandboxRunTests(unittest.TestCase):
    def test_run_simple_print(self):
        r = sb.run_code("print('salaam sandbox')")
        self.assertIn("✅", r)
        self.assertIn("salaam sandbox", r)

    def test_run_error_captured(self):
        r = sb.run_code("print(1/0)")
        self.assertIn("❌", r)
        self.assertIn("ZeroDivisionError", r)

    def test_blocked_code_never_runs(self):
        r = sb.run_code("import os\nprint(os.getcwd())")
        self.assertIn("⛔", r)
        self.assertNotIn("cwd", r.split("⛔")[0])

    def test_expr_shortcut(self):
        r = sb.run_expr("6 * 7")
        self.assertIn("42", r)

    def test_info(self):
        r = sb.info()
        self.assertIn("jail", r)
        self.assertIn("blocked", r)

    def test_timeout_value_clamped(self):
        # timeout 9999 → clamped to MAX_TIMEOUT (execution happens fast)
        r = sb.run_code("print('fast')", timeout=9999)
        self.assertIn("timeout 30s", r)


class DispatcherTests(unittest.TestCase):
    def test_non_sandbox_returns_none(self):
        self.assertIsNone(sb.handle_sandbox_command("aos hire q"))

    def test_validation(self):
        self.assertIn("❌", sb.handle_sandbox_command("sandbox run x"))
        self.assertIn("sandbox commands",
                      sb.handle_sandbox_command("sandbox bogus"))


if __name__ == "__main__":
    unittest.main()
