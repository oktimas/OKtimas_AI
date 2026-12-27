"""Real XLSX round-trip and safety tests for repo #124 ExcelJS."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest
import zipfile

from brain import repo124_exceljs as repo124


class Repo124ExcelJSTests(unittest.TestCase):
    def test_metadata_and_mit_attribution(self) -> None:
        info = repo124.info()
        self.assertEqual(info["number"], 124)
        self.assertEqual(info["package_version"], "4.4.0")
        self.assertEqual(info["license"], "MIT")
        self.assertTrue(info["package_available"])
        self.assertTrue((repo124.ROOT / "LICENSE.exceljs").is_file())

    def test_real_xlsx_create_read_and_no_overwrite(self) -> None:
        sheets = [{
            "name": "Empire",
            "rows": [["Metric", "Value", "Note"], ["Mission", 1000000000000, "Roman Urdu + English"], ["Safe", True, "No macros"]],
            "columns": [{"width": 20}, {"width": 18}, {"width": 28}],
            "freezeHeader": True,
            "autoFilter": True,
            "headerStyle": True,
        }]
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "empire.xlsx"
            result = repo124.create_xlsx(output, sheets, title="OKTIMAS test")
            self.assertTrue(result["ok"])
            self.assertGreater(output.stat().st_size, 100)
            with zipfile.ZipFile(output) as archive:
                self.assertIn("xl/workbook.xml", archive.namelist())
                self.assertIn("[Content_Types].xml", archive.namelist())
                self.assertNotIn("xl/vbaProject.bin", archive.namelist())
                self.assertIsNone(archive.testzip())
            original = output.read_bytes()
            with self.assertRaises(FileExistsError):
                repo124.create_xlsx(output, sheets)
            self.assertEqual(output.read_bytes(), original)

            read = repo124.read_workbook(output)
            self.assertTrue(read["ok"])
            self.assertFalse(read["macrosExecuted"])
            sheet = read["sheets"][0]
            self.assertEqual(sheet["name"], "Empire")
            self.assertEqual(sheet["rows"][1]["cells"][0]["value"], "Mission")
            self.assertEqual(sheet["rows"][1]["cells"][1]["value"], 1000000000000)
            self.assertEqual(sheet["rows"][2]["cells"][1]["value"], True)

    def test_no_remote_no_macro_and_no_partial_output(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            output = root / "x.xlsx"
            result = repo124.tool_create(output_path=str(output), sheets=[{"rows": [[float("nan")]]}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())
            result = repo124.tool_read(source_path="https://example.com/x.xlsx")
            self.assertFalse(result["ok"])
            result = repo124.tool_read(source_path=str(root / "x.xls"))
            self.assertFalse(result["ok"])
            result = repo124.tool_read(source_path=str(root / "x.xlsm"))
            self.assertFalse(result["ok"])


if __name__ == "__main__":
    unittest.main()
