"""Real headless Univer runtime tests for repo #127."""
from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from brain import repo127_univer as repo127


class Repo127UniverTests(unittest.TestCase):
    def test_metadata_apache_and_open_source_scope(self) -> None:
        info = repo127.info()
        self.assertEqual(info["number"], 127)
        self.assertEqual(info["package_version"], "1.7.0-alpha.0")
        self.assertEqual(info["license"], "Apache-2.0")
        self.assertTrue(info["package_available"])
        self.assertIn("commercial", info["scope"])
        self.assertTrue((repo127.ROOT / "LICENSE.univer").is_file())

    def test_real_univer_runtime_snapshot_save_and_no_overwrite(self) -> None:
        sheets = [{"id": "empire", "name": "Empire", "rows": [["Mission", 1000000000000], ["Safe", True]], "rowCount": 20, "columnCount": 5}]
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "univer.json"
            result = repo127.create_sheet_snapshot(output, sheets)
            self.assertTrue(result["ok"])
            self.assertEqual(result["sheet_count"], 1)
            self.assertEqual(result["snapshot"]["sheetOrder"], ["empire"])
            cells = result["snapshot"]["sheets"]["empire"]["cellData"]
            self.assertEqual(cells["0"]["0"]["v"], "Mission")
            self.assertEqual(cells["0"]["1"]["v"], 1000000000000)
            self.assertEqual(cells["1"]["1"]["v"], True)
            on_disk = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(on_disk, result["snapshot"])
            original = output.read_bytes()
            with self.assertRaises(FileExistsError):
                repo127.create_sheet_snapshot(output, sheets)
            self.assertEqual(output.read_bytes(), original)

    def test_unsafe_json_no_partial_and_no_macros(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            output = Path(td) / "x.json"
            result = repo127.tool_create(output_path=str(output), sheets=[{"rows": [["x"]], "__proto__": {"polluted": True}}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())
            result = repo127.tool_create(output_path=str(output), sheets=[{"rows": [[float("nan")]]}])
            self.assertFalse(result["ok"])
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
