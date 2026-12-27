"""PixiJS integration tests — PixiJS validate bridge (#81).

Covers: availability gate, empty source, script check via mocked node, never-raise,
and OKTIMAS memory.

Run: python -m unittest tests.test_pixijs_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import pixijs_integration as pj  # noqa: E402


class PixiJSCoreTests(unittest.TestCase):
    def test_off_by_default(self):
        with patch.object(pj, "_PIXIJS_NODE", ""), patch.object(pj, "_PIXIJS_AVAILABLE", False):
            self.assertFalse(pj.is_pixijs_available())
        self.assertFalse(pj.pixijs_validate("").get("ok", False))

    def test_validate_empty_source_fails_cleanly(self):
        r = pj.pixijs_validate("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_validate_success(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(pj, "_PIXIJS_NODE", "/usr/bin/node"):
            r = pj.pixijs_validate("export const config = 42;")
        self.assertTrue(r.get("ok"))
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/bin/node")
        self.assertEqual(args[1], "--check")

    @patch("subprocess.run")
    def test_validate_failure(self, mock_run):
        mock_run.return_value = MagicMock(returncode=1, stderr="SyntaxError", stdout="")
        with patch.object(pj, "_PIXIJS_NODE", "/usr/bin/node"):
            r = pj.pixijs_validate("export const = ;")
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_validate_never_raises(self, mock_run):
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(pj, "_PIXIJS_NODE", "/usr/bin/node"):
            r = pj.pixijs_validate("export const x = 1;")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class PixiJSInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = pj.pixijs_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/pixijs/pixijs")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("pixijs_validate", info.get("capabilities", []))


class PixiJSMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(pj.pixijs_memory_add("Game scene stored", namespace="pixijs"))
        hits = pj.pixijs_memory_search("game scene")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
