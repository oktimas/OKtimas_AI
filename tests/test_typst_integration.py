"""Typst integration tests — Typst compile bridge (Wave D #676).

Covers: availability gate, clean failure without CLI, compile via mocked
subprocess, never-raise behaviour, and OKTIMAS memory round-trip.

Run: python -m unittest tests.test_typst_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import typst_integration as tk  # noqa: E402


class TypstCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_off_by_default(self):
        self.assertFalse(tk.is_typst_available())
        self.assertFalse(tk.typst_compile("# Hello").get("ok", False))

    def test_compile_without_cli_fails_cleanly(self):
        with patch.object(tk, "_TYPS_CLI", ""), patch.object(tk, "_TYPS_AVAILABLE", False):
            r = tk.typst_compile("# Hello")
        self.assertFalse(r.get("ok"))
        self.assertIn("TYPST_CLI", str(r.get("error", "")))

    def test_compile_empty_source_fails_cleanly(self):
        with patch.object(tk, "_TYPS_CLI", "/usr/local/bin/typst"):
            r = tk.typst_compile("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_success(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(tk, "_TYPS_CLI", "/usr/local/bin/typst"):
            r = tk.typst_compile("# Hello", output="/tmp/typst_out.pdf")
        self.assertTrue(r.get("ok"))
        self.assertIn("pdf", r)
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/local/bin/typst")
        self.assertEqual(args[1], "compile")

    @patch("subprocess.run")
    def test_compile_failure(self, mock_run):
        mock_run.return_value = MagicMock(returncode=1, stderr="error: bad syntax", stdout="")
        with patch.object(tk, "_TYPS_CLI", "/usr/local/bin/typst"):
            r = tk.typst_compile("# Bad [", output="/tmp/typst_out2.pdf")
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_never_raises(self, mock_run):
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(tk, "_TYPS_CLI", "/usr/local/bin/typst"):
            r = tk.typst_compile("# Hello")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class TypstInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = tk.typst_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/typst/typst")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("typst_compile", info.get("capabilities", []))


class TypstMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(tk.typst_memory_add("Thesis cover compiled ok", namespace="typst"))
        hits = tk.typst_memory_search("thesis cover")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
