"""Offline end-to-end tests for repo #121 react-pdf integration."""
from __future__ import annotations

import json
from pathlib import Path
import shutil
import tempfile
import unittest

from brain import repo121_react_pdf as repo121


def _document(text: str = "OKTIMAS") -> dict:
    return {
        "type": "Document",
        "props": {"title": "OKTIMAS repo 121 test", "author": "OKTIMAS"},
        "children": [{
            "type": "Page",
            "props": {"size": "A4", "style": {"padding": 24}},
            "children": [{"type": "Text", "children": [text]}],
        }],
    }


class Repo121ReactPdfTests(unittest.TestCase):
    def test_metadata_and_pinned_mit_attribution(self) -> None:
        info = repo121.info()
        self.assertEqual(info["number"], 121)
        self.assertEqual(info["repo"], "https://github.com/diegomura/react-pdf")
        self.assertEqual(info["package_version"], "4.9.2")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["bridge_available"])
        self.assertTrue((repo121.BRIDGE.parent / "LICENSE.react-pdf").is_file())

    def test_rejects_non_document_and_non_json_without_writing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "bad.pdf"
            result = repo121.tool_render_pdf({"type": "Page"}, str(output))
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())
            document = _document()
            document["children"][0]["props"]["style"]["bad"] = float("nan")
            with self.assertRaises(ValueError):
                repo121.render_pdf(document, output)
            self.assertFalse(output.exists())

    @unittest.skipUnless(shutil.which("node"), "Node.js required")
    def test_real_pdf_render_and_no_overwrite(self) -> None:
        if not repo121.info()["package_available"]:
            self.skipTest("run npm install in integrations/repo121-react-pdf")
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "empire.pdf"
            result = repo121.render_pdf(_document(), output)
            self.assertTrue(result["ok"])
            self.assertGreater(result["bytes"], 100)
            original = output.read_bytes()
            self.assertTrue(original.startswith(b"%PDF-"))
            self.assertIn(b"%%EOF", original[-32:])
            with self.assertRaises(FileExistsError):
                repo121.render_pdf(_document("replacement"), output)
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
