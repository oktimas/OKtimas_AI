"""Mermaid integration tests — Mermaid render bridge (Wave D #677).

Covers: availability gate, clean failure without CLI, empty source, render via
mocked subprocess, never-raise behaviour, and OKTIMAS memory.

Run: python -m unittest tests.test_mermaid_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import mermaid_integration as mg  # noqa: E402


class MermaidCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_off_by_default(self):
        self.assertFalse(mg.is_mermaid_available())
        self.assertFalse(mg.mermaid_render("graph TD; A-->B").get("ok", False))

    def test_render_without_cli_fails_cleanly(self):
        with patch.object(mg, "_MERMAID_CLI", ""), patch.object(mg, "_MERMAID_AVAILABLE", False):
            r = mg.mermaid_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertIn("MERMAID_CLI", str(r.get("error", "")))

    def test_render_empty_source_fails_cleanly(self):
        with patch.object(mg, "_MERMAID_CLI", "/usr/local/bin/mmdc"):
            r = mg.mermaid_render("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_render_success(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(mg, "_MERMAID_CLI", "/usr/local/bin/mmdc"):
            r = mg.mermaid_render("graph TD; A-->B", output=str(Path(self.tmp.name) / "out.svg"))
        self.assertTrue(r.get("ok"))
        self.assertIn("output", r)
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/local/bin/mmdc")
        self.assertEqual(args[1], "compile")

    @patch("subprocess.run")
    def test_render_failure(self, mock_run):
        mock_run.return_value = MagicMock(returncode=1, stderr="mmdc: bad diagram", stdout="")
        with patch.object(mg, "_MERMAID_CLI", "/usr/local/bin/mmdc"):
            r = mg.mermaid_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_render_never_raises(self, mock_run):
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(mg, "_MERMAID_CLI", "/usr/local/bin/mmdc"):
            r = mg.mermaid_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class MermaidInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = mg.mermaid_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/mermaid-js/mermaid")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("mermaid_render", info.get("capabilities", []))


class MermaidMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(mg.mermaid_memory_add("Diagram render ok", namespace="mermaid"))
        hits = mg.mermaid_memory_search("diagram render")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
