"""Kroki integration tests — Kroki renderer bridge (#91).

Covers: availability gate, clean failure without base URL, empty source, render
via mocked requests, http error, never-raise behaviour, and OKTIMAS memory.

Run: python -m unittest tests.test_kroki_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import kroki_integration as kr  # noqa: E402


class KrokiCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_off_by_default(self):
        self.assertFalse(kr.is_kroki_available())
        self.assertFalse(kr.kroki_render("graph TD; A-->B").get("ok", False))

    def test_render_without_base_fails_cleanly(self):
        with patch.object(kr, "_KROKI_BASE_URL", ""), patch.object(kr, "_KROKI_AVAILABLE", False):
            r = kr.kroki_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertIn("KROKI_BASE_URL", str(r.get("error", "")))

    def test_render_empty_source_fails_cleanly(self):
        with patch.object(kr, "_KROKI_BASE_URL", "http://127.0.0.1:7500"):
            r = kr.kroki_render("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    @patch("requests.post")
    def test_render_success(self, mock_post):
        mock_post.return_value = MagicMock(status_code=200, text="<svg>diagram</svg>")
        with patch.object(kr, "_KROKI_BASE_URL", "http://127.0.0.1:7500"):
            r = kr.kroki_render("graph TD; A-->B")
        self.assertTrue(r.get("ok"))
        self.assertIn("<svg>", str(r.get("svg", "")))
        mock_post.assert_called_once()
        url = mock_post.call_args.args[0]
        self.assertIn("/diagram/svg", str(url))

    @patch("requests.post")
    def test_render_http_error(self, mock_post):
        mock_post.return_value = MagicMock(status_code=500, text="")
        with patch.object(kr, "_KROKI_BASE_URL", "http://127.0.0.1:7500"):
            r = kr.kroki_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertEqual(r.get("status"), 500)

    @patch("requests.post")
    def test_render_never_raises(self, mock_post):
        mock_post.side_effect = RuntimeError("boom")
        with patch.object(kr, "_KROKI_BASE_URL", "http://127.0.0.1:7500"):
            r = kr.kroki_render("graph TD; A-->B")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class KrokiInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = kr.kroki_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/yuzutech/kroki")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("kroki_render", info.get("capabilities", []))


class KrokiMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(kr.kroki_memory_add("Diagram rendered ok", namespace="kroki"))
        hits = kr.kroki_memory_search("diagram rendered")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
