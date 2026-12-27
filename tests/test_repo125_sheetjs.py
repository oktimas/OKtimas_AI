"""Real SheetJS tests for repo #125; no macros or remote sources."""
from __future__ import annotations

from pathlib import Path
import tempfile
import unittest

from brain import repo124_exceljs as exceljs_source
from brain import repo125_sheetjs as repo125


class Repo125SheetJSTests(unittest.TestCase):
    def test_metadata_and_apache_attribution(self) -> None:
        info = repo125.info()
        self.assertEqual(info["number"], 125)
        self.assertEqual(info["package_version"], "0.18.12")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["package_available"])
        self.assertTrue((repo125.ROOT / "LICENSE.sheetjs").is_file())

    def test_real_xlsx_and_csv_read_write_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            source = root / "source.xlsx"
            exceljs_source.create_xlsx(source, [{"name": "Data", "rows": [["Name", "Value"], ["Mission", 100], ["Roman Urdu", "English"]]}])
            read = repo125.read_workbook(source)
            self.assertTrue(read["ok"])
            self.assertFalse(read["macrosExecuted"])
            self.assertFalse(read["formulasCalculated"])
            self.assertEqual(read["sheets"][0]["rows"], [["Name", "Value"], ["Mission", 100], ["Roman Urdu", "English"]])

            output = root / "sheetjs.xlsx"
            created = repo125.create_xlsx(output, [{"name": "SheetJS", "rows": [["a", 1], ["b", 2]]}])
            self.assertTrue(created["ok"])
            original = output.read_bytes()
            with self.assertRaises(ValueError):
                repo125.create_xlsx(output, [{"rows": [["replacement"]]}])
            self.assertEqual(output.read_bytes(), original)
            roundtrip = repo125.read_workbook(output)
            self.assertEqual(roundtrip["sheets"][0]["rows"], [["a", 1], ["b", 2]])

            csv = root / "data.csv"
            csv.write_text("Name,Value\nMission,100\n", encoding="utf-8")
            csv_read = repo125.read_workbook(csv)
            self.assertEqual(csv_read["sheets"][0]["rows"], [["Name", "Value"], ["Mission", 100]])

    def test_no_remote_and_no_partial(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            result = repo125.tool_read(source_path="https://example.com/x.xlsx")
            self.assertFalse(result["ok"])
            output = root / "x.xlsx"
            result = repo125.tool_create(output_path=str(output), sheets=[{"rows": [[float("nan")]]}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
