"""D2 integration tests — D2 compile bridge (#87).

Covers: availability gate, clean failure without CLI, source-path validation,
compile via mocked subprocess, never-raise behaviour, and OKTIMAS memory.

Run: python -m unittest tests.test_d2_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import d2_integration as d2  # noqa: E402


class D2CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_off_by_default(self):
        self.assertFalse(d2.is_d2_available())
        self.assertFalse(d2.d2_compile("/tmp/x.d2").get("ok", False))

    def test_compile_without_cli_fails_cleanly(self):
        with patch.object(d2, "_D2_CLI", ""), patch.object(d2, "_D2_AVAILABLE", False):
            r = d2.d2_compile("/tmp/x.d2")
        self.assertFalse(r.get("ok"))
        self.assertIn("D2_CLI", str(r.get("error", "")))

    def test_compile_empty_source_fails_cleanly(self):
        with patch.object(d2, "_D2_CLI", "/usr/local/bin/d2"):
            r = d2.d2_compile("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    def test_compile_missing_file_fails_cleanly(self):
        with patch.object(d2, "_D2_CLI", "/usr/local/bin/d2"):
            r = d2.d2_compile("/nonexistent_dir_9x8z/x.d2")
        self.assertFalse(r.get("ok"))
        self.assertIn("not found", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_success(self, mock_run):
        src = Path(self.tmp.name) / "doc.d2"
        src.write_text("a -> b -> c", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(d2, "_D2_CLI", "/usr/local/bin/d2"):
            r = d2.d2_compile(str(src))
        self.assertTrue(r.get("ok"))
        self.assertIn("output", r)
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/local/bin/d2")
        self.assertEqual(args[1], str(src))

    @patch("subprocess.run")
    def test_compile_failure(self, mock_run):
        src = Path(self.tmp.name) / "doc.d2"
        src.write_text("x", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=1, stderr="d2: error", stdout="")
        with patch.object(d2, "_D2_CLI", "/usr/local/bin/d2"):
            r = d2.d2_compile(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_compile_never_raises(self, mock_run):
        src = Path(self.tmp.name) / "doc.d2"
        src.write_text("x", encoding="utf-8")
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(d2, "_D2_CLI", "/usr/local/bin/d2"):
            r = d2.d2_compile(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class D2InfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = d2.d2_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/terrastruct/d2")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("d2_compile", info.get("capabilities", []))


class D2MemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(d2.d2_memory_add("Diagram compiled ok", namespace="d2"))
        hits = d2.d2_memory_search("diagram compiled")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
