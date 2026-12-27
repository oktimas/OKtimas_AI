"""Offline + real Chromium tests for repo #123 Paged.js integration."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from brain import repo123_pagedjs as repo123


def _has_chromium() -> bool:
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            return Path(p.chromium.executable_path).is_file()
    except Exception:
        return False


class Repo123PagedjsTests(unittest.TestCase):
    def test_metadata_and_mit_attribution(self) -> None:
        info = repo123.info()
        self.assertEqual(info["number"], 123)
        self.assertEqual(info["package_version"], "0.5.0-beta.2")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["pagedjs_polyfill_available"])
        self.assertTrue((repo123.ROOT / "LICENSE.pagedjs").is_file())

    def test_rejects_bad_inputs_without_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = repo123.tool_render_pdf(output_path=str(root / "x.pdf"), html="x", source_path=str(root / "x.html"))
            self.assertFalse(result["ok"])
            self.assertFalse((root / "x.pdf").exists())
            result = repo123.tool_render_pdf(output_path=str(root / "x.pdf"), source_path="https://example.com/x.html")
            self.assertFalse(result["ok"])
            self.assertFalse((root / "x.pdf").exists())

    @unittest.skipUnless(repo123.POLYFILL.is_file() and _has_chromium(), "local Chromium + Paged.js required")
    def test_real_pagedjs_chromium_pdf_and_no_overwrite(self) -> None:
        html = """<!doctype html><html><head><style>
        @page { size: A4; margin: 12mm; }
        h1 { break-after: page; } .x { break-before: page; }
        </style></head><body><h1>OKTIMAS</h1><p>Roman Urdu + English</p><p class='x'>Page two</p></body></html>"""
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "paged.pdf"
            result = repo123.render_paged_pdf(output, html=html, timeout_seconds=60)
            self.assertTrue(result["ok"])
            data = output.read_bytes()
            self.assertTrue(data.startswith(b"%PDF-"))
            self.assertIn(b"%%EOF", data[-32:])
            self.assertGreater(len(data), 100)
            original = data
            with self.assertRaises(FileExistsError):
                repo123.render_paged_pdf(output, html="replacement")
            self.assertEqual(output.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
