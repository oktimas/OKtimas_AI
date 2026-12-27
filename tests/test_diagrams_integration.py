"""Diagrams integration tests — Diagrams generate bridge (#92).

Covers: availability gate, empty source, generate via injected package, never-raise.

Run: python -m unittest tests.test_diagrams_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import diagrams_integration as dg  # noqa: E402


class DiagramsCoreTests(unittest.TestCase):
    def test_off_by_default(self):
        self.assertFalse(dg.is_diagrams_available())
        self.assertFalse(dg.diagrams_generate("").get("ok", False))

    def test_generate_empty_source_fails_cleanly(self):
        r = dg.diagrams_generate("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    def test_generate_via_injected_package(self):
        src = "with Diagram('demo') as d:\n    pass\n"
        with patch.object(dg, "_pkg_available", return_value=True):
            r = dg.diagrams_generate(src, output="diagram_out")
        self.assertTrue(r.get("ok"))

    def test_generate_never_raises(self):
        r = dg.diagrams_generate("this is not python !!!")
        self.assertFalse(r.get("ok"))


class DiagramsInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = dg.diagrams_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/mingrammer/diagrams")
        self.assertEqual(info.get("license"), "MIT")
        self.assertIn("diagrams_generate", info.get("capabilities", []))


class DiagramsMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(dg.diagrams_memory_add("Diagram generated ok", namespace="diagrams"))
        hits = dg.diagrams_memory_search("diagram generated")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
