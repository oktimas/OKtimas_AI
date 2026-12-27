import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
Tests for OKTIMAS Document Maker v100 C-Suite Deliverables
"""
import os
import unittest
import tempfile
from unittest.mock import patch
from docx import Document
from openpyxl import load_workbook

from tools.document_maker import (
    _valid_xlsx_formula,
    _plan_xlsx,
    update_workbook_copy,
    render_docx,
    render_xlsx,
    render_pptx,
    make_document,
    document_command
)


class TestDocumentMakerV100(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_render_docx_with_callout(self):
        plan = {
            "title": "OKTIMAS Strategic Architecture 2026",
            "summary": "OKTIMAS represents the pinnacle of multi-agent distributed intelligence.",
            "sections": [
                {
                    "heading": "1. Executive Directive",
                    "paragraphs": [
                        "Leading the global shift towards agentic autonomy.",
                        "- Point Alpha: Self-evolving codebase",
                        "- Point Beta: Zero-latency voice streaming"
                    ]
                }
            ]
        }
        out_path = os.path.join(self.temp_dir.name, "test_doc.docx")
        render_docx(plan, out_path)
        self.assertTrue(os.path.exists(out_path))
        self.assertGreater(os.path.getsize(out_path), 5000)

        # Inspect generated docx
        doc = Document(out_path)
        # Check text exists
        full_text = " ".join([p.text for p in doc.paragraphs])
        self.assertIn("OKTIMAS Strategic Architecture", full_text)
        self.assertIn("Leading the global shift", full_text)
        # Verify table callout exists
        self.assertGreaterEqual(len(doc.tables), 1)
        self.assertIn("EXECUTIVE SUMMARY", doc.tables[0].cell(0, 0).text)

    def test_render_xlsx_with_zebra_and_freeze_panes(self):
        plan = {
            "sheets": [
                {
                    "name": "Financials",
                    "headers": ["Quarter", "Revenue (M$)", "Net Margin (%)", "Status"],
                    "rows": [
                        ["Q1 2026", 12.5, "24%", "Exceeded"],
                        ["Q2 2026", 18.2, "28%", "Target Met"],
                        ["Q3 2026", 25.0, "31%", "Target Met"]
                    ]
                }
            ]
        }
        out_path = os.path.join(self.temp_dir.name, "test_sheet.xlsx")
        render_xlsx(plan, out_path)
        self.assertTrue(os.path.exists(out_path))

        wb = load_workbook(out_path)
        self.assertIn("Financials", wb.sheetnames)
        ws = wb["Financials"]
        self.assertEqual(ws.freeze_panes, "A2")
        self.assertEqual(ws.cell(row=1, column=1).value, "Quarter")
        self.assertEqual(ws.cell(row=2, column=2).value, 12.5)
        self.assertEqual(ws.auto_filter.ref, "A1:D4")

    def test_render_xlsx_with_formula_cells_and_literal_formula_like_data(self):
        plan = {
            "sheets": [
                {
                    "name": "Budget",
                    "headers": ["Item", "Unit cost", "Quantity", "Total"],
                    "rows": [
                        ["=not a formula", 12, 3, None],
                        ["Pencils", 2, 5, None],
                    ],
                    "formulas": {"D2": "=B2*C2", "D3": "=PRODUCT(B3,C3)", "D4": "=SUM(D2:D3)"},
                }
            ]
        }
        out_path = os.path.join(self.temp_dir.name, "formulas.xlsx")
        render_xlsx(plan, out_path)

        wb = load_workbook(out_path, data_only=False)
        ws = wb["Budget"]
        self.assertEqual(ws["A2"].value, "=not a formula")
        self.assertEqual(ws["A2"].data_type, "s")
        self.assertEqual(ws["D2"].value, "=B2*C2")
        self.assertEqual(ws["D2"].data_type, "f")
        self.assertEqual(ws["D4"].value, "=SUM(D2:D3)")
        self.assertEqual(ws.auto_filter.ref, "A1:D4")
        self.assertTrue(wb.calculation.fullCalcOnLoad)
        self.assertTrue(wb.calculation.forceFullCalc)

    def test_rejects_external_or_unapproved_formula_functions(self):
        self.assertFalse(_valid_xlsx_formula("=HYPERLINK(\"https://bad.example\",\"open\")"))
        self.assertFalse(_valid_xlsx_formula("=WEBSERVICE(A1)"))
        self.assertFalse(_valid_xlsx_formula("=SUM([other.xlsx]Sheet1!A1:A2)"))
        self.assertTrue(_valid_xlsx_formula("=IF(A1>0,ROUND(A1,2),0)"))

        out_path = os.path.join(self.temp_dir.name, "unsafe.xlsx")
        with self.assertRaisesRegex(ValueError, "unsafe spreadsheet formula"):
            render_xlsx({
                "sheets": [{
                    "name": "Unsafe",
                    "headers": ["Value"],
                    "rows": [[1]],
                    "formulas": {"A2": "=HYPERLINK(\"https://bad.example\",\"open\")"},
                }]
            }, out_path)

    def test_xlsx_planner_requests_formula_mappings(self):
        with patch("tools.document_maker._ask_json", return_value=None) as ask:
            _plan_xlsx("budget planner", "")
        self.assertIn('"formulas"', ask.call_args.args[0])

    def test_existing_workbook_edits_are_saved_to_a_copy(self):
        source = os.path.join(self.temp_dir.name, "source.xlsx")
        output_dir = os.path.join(self.temp_dir.name, "generated")
        from openpyxl import Workbook
        workbook = Workbook()
        workbook.active.title = "Budget"
        workbook.active["A1"] = "Category"
        workbook.active["B1"] = "Amount"
        workbook.active["B2"] = 12
        workbook.save(source)

        with patch("tools.document_maker.SAVE_DIR", output_dir):
            output = update_workbook_copy(source, "Budget", "B2", "25")
            formula_output = update_workbook_copy(
                source, "Budget", "B3", "=SUM(B2:B2)", formula=True
            )

        original = load_workbook(source, data_only=False)
        edited = load_workbook(output, data_only=False)
        formula_edited = load_workbook(formula_output, data_only=False)
        self.assertEqual(original["Budget"]["B2"].value, 12)
        self.assertEqual(edited["Budget"]["B2"].value, 25)
        self.assertEqual(formula_edited["Budget"]["B3"].value, "=SUM(B2:B2)")
        self.assertTrue(formula_edited.calculation.fullCalcOnLoad)
        self.assertNotEqual(output, formula_output)

    def test_workbook_edit_rejects_bad_formula_or_missing_sheet(self):
        source = os.path.join(self.temp_dir.name, "source.xlsx")
        from openpyxl import Workbook
        Workbook().save(source)
        with patch("tools.document_maker.SAVE_DIR", os.path.join(self.temp_dir.name, "generated")):
            with self.assertRaisesRegex(ValueError, "unsupported ya unsafe"):
                update_workbook_copy(
                    source, "Sheet", "A1",
                    "=HYPERLINK(\"https://bad.example\",\"open\")", formula=True,
                )
            with self.assertRaisesRegex(ValueError, "Worksheet nahi mili"):
                update_workbook_copy(source, "Missing", "A1", "value")

    def test_excel_edit_commands_route_to_copy_editor(self):
        with patch("tools.document_maker.update_workbook_copy", return_value="output.xlsx") as edit:
            result = document_command(
                'excel formula | C:\\Data\\budget.xlsx | Budget | C10 | =SUM(C2:C9)'
            )
        self.assertIn("Original file was not changed", result)
        edit.assert_called_once_with(
            "C:\\Data\\budget.xlsx", "Budget", "C10", "=SUM(C2:C9)", formula=True
        )

    def test_render_pptx(self):
        plan = {
            "title": "OKTIMAS Master Pitch",
            "subtitle": "World Dominance Roadmap",
            "slides": [
                {
                    "title": "Cognitive Multi-Agent Swarm",
                    "bullets": ["6 Autonomous Specialists", "Zero Hallucination Pipeline"]
                }
            ]
        }
        out_path = os.path.join(self.temp_dir.name, "test_pres.pptx")
        render_pptx(plan, out_path)
        self.assertTrue(os.path.exists(out_path))
        self.assertGreater(os.path.getsize(out_path), 5000)

    def test_document_command(self):
        res_none = document_command("hello brother")
        self.assertIsNone(res_none)

        res_no_topic = document_command("ek document banao")
        self.assertIn("Topic bhi batao", res_no_topic)


if __name__ == "__main__":
    unittest.main()
