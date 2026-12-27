"""Real DOCX OOXML test for repo #126 docx."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import zipfile

from brain import repo126_docx as repo126


class Repo126DocxTests(unittest.TestCase):
    def test_metadata_and_mit_attribution(self) -> None:
        info = repo126.info()
        self.assertEqual(info["number"], 126)
        self.assertEqual(info["package_version"], "9.16.2")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["package_available"])
        self.assertTrue((repo126.ROOT / "LICENSE.docx").is_file())

    def test_real_docx_create_ooxml_and_no_overwrite(self) -> None:
        sections = [{
            "orientation": "portrait",
            "children": [
                {"type": "paragraph", "heading": 1, "text": "OKTIMAS Empire"},
                {"type": "paragraph", "children": [{"type": "run", "text": "Roman Urdu + English", "bold": True}, {"type": "run", "text": " — safe", "italic": True}]},
                {"type": "table", "rows": [{"header": True, "cells": ["Mission", "Value"]}, {"cells": ["Trillion", 1000000000000]}]},
            ],
        }, {"orientation": "landscape", "children": ["Second section"]}]
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "empire.docx"
            result = repo126.create_docx(output, sections, title="OKTIMAS test")
            self.assertTrue(result["ok"])
            self.assertGreater(output.stat().st_size, 100)
            with zipfile.ZipFile(output) as archive:
                names = set(archive.namelist())
                self.assertIn("word/document.xml", names)
                self.assertIn("[Content_Types].xml", names)
                self.assertNotIn("word/vbaProject.bin", names)
                self.assertIsNone(archive.testzip())
                document = archive.read("word/document.xml").decode("utf-8")
                self.assertIn("OKTIMAS Empire", document)
                self.assertIn("Second section", document)
                self.assertIn("w:tbl", document)
            original = output.read_bytes()
            with self.assertRaises(FileExistsError):
                repo126.create_docx(output, sections)
            self.assertEqual(output.read_bytes(), original)

    def test_rejects_unsafe_json_and_no_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "x.docx"
            result = repo126.tool_create(output_path=str(output), sections=[{"children": [], "__proto__": {"x": 1}}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())
            result = repo126.tool_create(output_path=str(output), sections=[{"children": [{"type": "paragraph", "text": float("nan")}]}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())
            with self.assertRaises(ValueError):
                repo126.create_docx(Path(td) / "x.docm", [{"children": []}])


if __name__ == "__main__":
    unittest.main()
