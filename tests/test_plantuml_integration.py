"""PlantUML integration tests — PlantUML generate bridge (#86).

Covers: availability gate, clean failure without jar, source-path validation,
generate via mocked subprocess, never-raise behaviour, and OKTIMAS memory.

Run: python -m unittest tests.test_plantuml_integration -v
"""
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from brain import memory_layer as ml  # noqa: E402
from brain import plantuml_integration as pl  # noqa: E402


class PlantUMLCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def test_off_by_default(self):
        self.assertFalse(pl.is_plantuml_available())
        self.assertFalse(pl.plantuml_generate("/tmp/x.puml").get("ok", False))

    def test_generate_without_jar_fails_cleanly(self):
        with patch.object(pl, "_PLANTUML_JAR", ""), patch.object(pl, "_PLANTUML_AVAILABLE", False):
            r = pl.plantuml_generate("/tmp/x.puml")
        self.assertFalse(r.get("ok"))
        self.assertIn("PLANTUML_JAR", str(r.get("error", "")))

    def test_generate_empty_source_fails_cleanly(self):
        with patch.object(pl, "_PLANTUML_JAR", "/opt/plantuml/plantuml.jar"):
            r = pl.plantuml_generate("")
        self.assertFalse(r.get("ok"))
        self.assertIn("source", str(r.get("error", "")))

    def test_generate_missing_file_fails_cleanly(self):
        with patch.object(pl, "_PLANTUML_JAR", "/opt/plantuml/plantuml.jar"):
            r = pl.plantuml_generate("/nonexistent_dir_9x8z/x.puml")
        self.assertFalse(r.get("ok"))
        self.assertIn("not found", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_generate_success(self, mock_run):
        src = Path(self.tmp.name) / "doc.puml"
        src.write_text("@startuml\nAlice -> Bob: hi\n@enduml", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=0, stderr="", stdout="")
        with patch.object(pl, "_PLANTUML_JAR", "/opt/plantuml/plantuml.jar"):
            r = pl.plantuml_generate(str(src))
        self.assertTrue(r.get("ok"))
        self.assertIn("pdf", r)
        mock_run.assert_called_once()
        args = mock_run.call_args.args[0]
        self.assertEqual(args[0], "java")
        self.assertEqual(args[1], "-jar")
        self.assertEqual(args[2], "/opt/plantuml/plantuml.jar")

    @patch("subprocess.run")
    def test_generate_failure(self, mock_run):
        src = Path(self.tmp.name) / "doc.puml"
        src.write_text("x", encoding="utf-8")
        mock_run.return_value = MagicMock(returncode=1, stderr="plantuml: error", stdout="")
        with patch.object(pl, "_PLANTUML_JAR", "/opt/plantuml/plantuml.jar"):
            r = pl.plantuml_generate(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("failed", str(r.get("error", "")))

    @patch("subprocess.run")
    def test_generate_never_raises(self, mock_run):
        src = Path(self.tmp.name) / "doc.puml"
        src.write_text("x", encoding="utf-8")
        mock_run.side_effect = RuntimeError("boom")
        with patch.object(pl, "_PLANTUML_JAR", "/opt/plantuml/plantuml.jar"):
            r = pl.plantuml_generate(str(src))
        self.assertFalse(r.get("ok"))
        self.assertIn("RuntimeError", str(r.get("error", "")))


class PlantUMLInfoTests(unittest.TestCase):
    def test_get_info_shape(self):
        info = pl.plantuml_get_info()
        self.assertEqual(info.get("repo"), "https://github.com/plantuml/plantuml")
        self.assertEqual(info.get("license"), "LGPL-3.0")
        self.assertIn("plantuml_generate", info.get("capabilities", []))


class PlantUMLMemoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        p = patch.object(ml, "STATE_FILE", str(Path(self.tmp.name) / "memory_state.json"))
        p.start()
        self.addCleanup(p.stop)

    def test_memory_roundtrip(self):
        self.assertTrue(pl.plantuml_memory_add("Diagram generated ok", namespace="plantuml"))
        hits = pl.plantuml_memory_search("diagram generated")
        self.assertTrue(hits)


if __name__ == "__main__":
    unittest.main()
