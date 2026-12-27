"""Tectonic integration tests — Tectonic LaTeX compile bridge (#83).

Covers: availability gate, clean failure without CLI, source-path validation,
compile via mocked subprocess, never-raise behaviour, and OKTIMAS memory.

Run: python -m unittest tests.test_tectonic_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import tectonic_integration as tk  # noqa: E402


class TectonicCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_off_by_default(self):
        self.assertFalse(tk.is_tectonic_available())
        self.assertFalse(tk.tectonic_compile("/tmp/x.tex").get("ok", False))

    def test_compile_without_cli_fails_cleanly(self):
        with patch.object(tk, "_TECTONIC_CLI", ""), patch.object(tk, "_TECTONIC_AVAILABLE", False):
            r = tk.tectonic_compile("/tmp/x.tex")
        self.assertFalse(r.get("ok"))
        self.assertIn("TECTONIC_CLI", str(r.get("error", "")))

    def test_compile_empty_source_fails_cleanly(self):
        with patch.object(tk, "_TECTONIC_CLI", "/usr/local/bin/tectonic"):
            r = tk.tectonic_compile("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    def test_compile_missing_file_fails_cleanly(self):
        with patch.object(tk, "_TECTONIC_CLI", "/usr/local/bin/tectonic"):
            r = tk.tectonic_compile("/nonexistent_dir_9x8z/x.tex")
        self.assertFalse(r.get("ok"))
        self.assertIn("not found", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_success(self, mock_run):
        src = Path(self.tmp.name) / "doc.tex"
        src.write_text("\\documentclass{article}\\begin{document}Hi\\end{document}", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(tk, "_TECTONIC_CLI", "/usr/local/bin/tectonic"):
            r = tk.tectonic_compile(str(src))
        self.assertTrue(r.get("ok"))
        self.assertIn("pdf", r)
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/local/bin/tectonic")
        self.assertEqual(args[1], str(src))

    @patch("subprocess.run")
    def test_compile_failure(self, mock_run):
        src = Path(self.tmp.name) / "doc.tex"
        src.write_text("x", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=1, stderr="tectonic: error", stdout="")
        with patch.object(tk, "_TECTONIC_CLI", "/usr/local/bin/tectonic"):
            r = tk.tectonic_compile(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_never_raises(self, mock_run):
        src = Path(self.tmp.name) / "doc.tex"
        src.write_text("x", encoding="utf-8")
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(tk, "_TECTONIC_CLI", "/usr/local/bin/tectonic"):
            r = tk.tectonic_compile(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class TectonicInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = tk.tectonic_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/tectonic-typesetting/tectonic")
        self.assertEqual(info.get("license"), "Apache-2.0")
        self.assertIn("tectonic_compile", info.get("capabilities", []))


class TectonicMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(tk.tectonic_memory_add("Thesis compiled ok", namespace="tectonic"))
        hits = tk.tectonic_memory_search("thesis compiled")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
