"""Offline tests — batch 16 (Tabula / PDF tables #443) with a REAL generated PDF."""
from __future__ import annotations

import os
import tempfile
import unittest

from brain import tabula_integration as tab


def _make_pdf(path: str) -> None:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas

    canvas_obj = canvas.Canvas(path, pagesize=letter)
    width, height = letter
    x0, top = 72, height - 100
    col_w = 120
    rows = [["Product", "Units", "Price"],
            ["Alpha", "10", "1.50"],
            ["Beta", "20", "2.25"]]
    canvas_obj.setLineWidth(1)
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            canvas_obj.drawString(x0 + c * col_w + 4, top - r * 24, cell)
    # horizontal + vertical grid lines so the extractor sees a table
    for r in range(len(rows) + 1):
        y = top - r * 24 + 8
        canvas_obj.line(x0, y, x0 + col_w * 3, y)
    for c in range(4):
        x = x0 + c * col_w
        canvas_obj.line(x, top + 8, x, top - len(rows) * 24 + 8)
    canvas_obj.showPage()
    canvas_obj.save()


class TabulaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.mkdtemp(prefix="okt_pdf_")
        cls.pdf = os.path.join(cls.tmp, "table.pdf")
        _make_pdf(cls.pdf)

    @classmethod
    def tearDownClass(cls) -> None:
        try:
            os.unlink(cls.pdf)
            os.rmdir(cls.tmp)
        except OSError:
            pass

    def test_extract_real_tables(self) -> None:
        out = tab.extract_tables(self.pdf)
        self.assertTrue(out["ok"], out)
        self.assertGreaterEqual(out["count"], 1)
        table = out["tables"][0]
        cells = [c for row in table["data"] for c in row]
        self.assertIn("Product", cells)
        self.assertIn("Beta", cells)
        self.assertIn("2.25", cells)

    def test_csv(self) -> None:
        out = tab.extract_tables(self.pdf)
        csv_out = tab.tables_to_csv(out["tables"])
        self.assertTrue(csv_out["ok"], csv_out)
        self.assertIn("Product,Units,Price", csv_out["csv"])
        self.assertIn("Alpha,10,1.50", csv_out["csv"])

    def test_validation(self) -> None:
        self.assertFalse(tab.extract_tables("")["ok"])
        self.assertFalse(tab.extract_tables(self.pdf + ".nope")["ok"])
        clamped = tab.extract_tables(self.pdf, max_pages=0)
        self.assertTrue(clamped["ok"])
        self.assertEqual(clamped["pages"], 1)

    def test_not_pdf(self) -> None:
        txt = os.path.join(self.tmp, "x.txt")
        with open(txt, "w", encoding="utf-8") as fh:
            fh.write("hello")
        try:
            self.assertFalse(tab.extract_tables(txt)["ok"])
        finally:
            os.unlink(txt)

    def test_csv_errors(self) -> None:
        self.assertFalse(tab.tables_to_csv("nope")["ok"])


class MetadataTests(unittest.TestCase):
    def test_license(self) -> None:
        info = tab.info()
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["available"])
        self.assertIn("pdfplumber", info["engine"] if "engine" in info else info["note"])


if __name__ == "__main__":
    unittest.main()
