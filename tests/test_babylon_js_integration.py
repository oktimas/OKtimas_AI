"""Babylon.js integration tests — Babylon.js validate bridge (#83).

Covers: availability gate, empty source, script check via mocked node, never-raise,
and OKTIMAS memory.

Run: python -m unittest tests.test_babylon_js_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import babylon_js_integration as bb  # noqa: E402


class BabylonJSValidateTests(unittest.TestCase):
    def test_validate_empty_source_fails_cleanly(self):
        r = bb.babylon_validate("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_validate_success(self, mock_run):
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(bb, "_BABYLON_JS_NODE", "/usr/bin/node"):
            r = bb.babylon_validate("class Foo { Bar() {} }")
        self.assertTrue(r.get("ok"))
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "/usr/bin/node")
        self.assertEqual(args[1], "--check")

    @patch("subprocess.run")
    def test_validate_failure(self, mock_run):
        mock_run.return_value = MagicMock(returncode=1, stderr="SyntaxError", stdout="")
        with patch.object(bb, "_BABYLON_JS_NODE", "/usr/bin/node"):
            r = bb.babylon_validate("class Foo { Bar() {}")
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_validate_never_raises(self, mock_run):
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(bb, "_BABYLON_JS_NODE", "/usr/bin/node"):
            r = bb.babylon_validate("class Foo {}")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class BabylonJSInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = bb.babylon_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/BabylonJS/Babylon.js")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("babylon_validate", info.get("capabilities", []))


class BabylonJSMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(bb.babylon_memory_add("Game scene stored", namespace="babylon_js"))
        hits = bb.babylon_memory_search("game scene")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
