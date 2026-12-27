"""Excalidraw integration tests — Excalidraw validate bridge (#88).

Covers: availability gate, empty source, valid JSON, invalid JSON, never-raise,
and OKTIMAS memory.

Run: python -m unittest tests.test_excalidraw_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import excalidraw_integration as ex  # noqa: E402


class ExcalidrawCoreTests(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(ex.is_excalidraw_available())
        self.assertFalse(ex.excalidraw_validate("").get("ok", False))

    def test_validate_empty_source_fails_cleanly(self):
        r = ex.excalidraw_validate("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    def test_validate_valid_json(self):
        r = ex.excalidraw_validate('{"diagram": "graph TD; A-->B", "mime": "text/plain"}')
        self.assertTrue(r.get("ok"))
        self.assertTrue(r.get("valid"))

    def test_validate_invalid_json(self):
        r = ex.excalidraw_validate("{not json at all")
        self.assertFalse(r.get("ok"))

    def test_validate_never_raises(self):
        r = ex.excalidraw_validate('{"ok": true, "weird": ')
        self.assertFalse(r.get("ok"))

    def test_validate_non_object_json(self):
        # valid JSON but not an object -> not a diagram payload
        r = ex.excalidraw_validate("[1,2,3]")
        self.assertFalse(r.get("ok"))


class ExcalidrawInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = ex.excalidraw_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/excalidraw/excalidraw")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("excalidraw_validate", info.get("capabilities", []))


class ExcalidrawMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(ex.excalidraw_memory_add("Diagram source stored", namespace="excalidraw"))
        hits = ex.excalidraw_memory_search("diagram source")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
