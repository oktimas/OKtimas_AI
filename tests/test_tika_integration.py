"""Tika integration tests — Apache Tika content extraction bridge (Wave E #1538).

Covers: availability gate, clean failure without endpoint, text extraction via
tika-server REST contract (mocked HTTP), never-raise behaviour, and OKTIMAS
memory round-trip inside the tika namespace.

Run: python -m unittest tests.test_tika_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import tika_integration as tk  # noqa: E402


class TikaCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_off_by_default(self):
        self.assertFalse(tk.is_tika_available())
        self.assertFalse(tk.tika_extract_text("hello world").get("ok", False))

    def test_extract_without_endpoint_fails_cleanly(self):
        with patch.object(tk, "_TIKA_ENDPOINT", ""), patch.object(tk, "_TIKA_AVAILABLE", False):
            r = tk.tika_extract_text("hello world")
        self.assertFalse(r.get("ok"))
        self.assertIn("TIKA_ENDPOINT", str(r.get("error", "")))

    @patch("requests.post")
    def test_extract_text_success(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.headers = {"content-type": "application/json"}
        mock_resp.json.return_value = [{"Content": "Hello extracted world"}]
        mock_post.return_value = mock_resp
        with patch.object(tk, "_TIKA_ENDPOINT", "http://127.0.0.1:9997"):
            r = tk.tika_extract_text("hello world", filename="doc.pdf")
        self.assertTrue(r.get("ok"))
        self.assertIn("Hello extracted world", str(r.get("content", "")))
        self.assertEqual(r.get("filename"), "doc.pdf")
        mock_post.assert_called_once()
        self.assertIn("/content", str(mock_post.call_args.args[0]))

    @patch("requests.post")
    def test_extract_text_http_error(self, mock_post):
        mock_resp = MagicMock()
        mock_resp.status_code = 503
        mock_post.return_value = mock_resp
        with patch.object(tk, "_TIKA_ENDPOINT", "http://127.0.0.1:9997"):
            r = tk.tika_extract_text("x", filename="a.txt")
        self.assertFalse(r.get("ok"))
        self.assertEqual(r.get("status"), 503)

    @patch("requests.post")
    def test_extract_text_never_raises(self, mock_post):
        mock_post.side_effect = RuntimeError("boom")
        with patch.object(tk, "_TIKA_ENDPOINT", "http://127.0.0.1:9997"):
            r = tk.tika_extract_text("x")
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class TikaInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = tk.tika_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/apache/tika")
        self.assertEqual(info.get("license"), "Apache-2.0")
        self.assertIn("tika_extract_text", info.get("capabilities", []))


class TikaMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(tk.tika_memory_add("Invoice #12345 approved by finance", namespace="tika"))
        hits = tk.tika_memory_search("invoice approval")
        self.assertTrue(hits)
        self.assertIn("Invoice", str(hits[0].get("text", "")))


if __name__ == "__main__":
    unittest.main()
