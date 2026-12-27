import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""
Tests for OKTIMAS Data Analyst v100 Engine
"""
import os
import unittest
import tempfile
import pandas as pd
from unittest.mock import patch

from tools.data_analyst import (
    _load,
    _detect_outliers,
    _correlations,
    _profile,
    _charts,
    analyze,
    analyst_command
)


class TestDataAnalystV100(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_load_csv_and_json(self):
        df_src = pd.DataFrame({
            "name": ["A", "B", "C", "D"],
            "val": [10, 20, 30, 40]
        })
        csv_path = os.path.join(self.temp_dir.name, "sample.csv")
        df_src.to_csv(csv_path, index=False)

        json_path = os.path.join(self.temp_dir.name, "sample.json")
        df_src.to_json(json_path)

        df_loaded_csv = _load(csv_path)
        self.assertIsNotNone(df_loaded_csv)
        self.assertEqual(len(df_loaded_csv), 4)

        df_loaded_json = _load(json_path)
        self.assertIsNotNone(df_loaded_json)
        self.assertEqual(len(df_loaded_json), 4)

    def test_detect_outliers_iqr(self):
        # 10 normal items and 1 extreme outlier
        normal = [10.0, 10.5, 11.0, 10.2, 10.8, 10.1, 10.9, 10.4, 10.6, 10.3]
        outlier = [150.0]
        series = pd.Series(normal + outlier)
        count, samples = _detect_outliers(series)
        self.assertGreaterEqual(count, 1)
        self.assertIn(150.0, samples)

    def test_correlations(self):
        df = pd.DataFrame({
            "x": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
            "y": [2, 4, 6, 8, 10, 12, 14, 16, 18, 20],  # perfect positive
            "z": [10, 9, 8, 7, 6, 5, 4, 3, 2, 1],       # perfect negative
        })
        corrs = _correlations(df)
        self.assertGreaterEqual(len(corrs), 2)
        top = corrs[0]
        self.assertIn(top["strength"], ["Strong"])

    def test_profile(self):
        df = pd.DataFrame({
            "age": [20, 25, 30, 35, 40, 45, 50, 55, 60, 200],
            "category": ["X", "Y", "X", "Y", "X", "Y", "Z", "Z", "X", "Y"]
        })
        prof = _profile(df)
        self.assertEqual(prof["rows"], 10)
        self.assertEqual(prof["cols"], 2)
        col_names = [c["name"] for c in prof["columns"]]
        self.assertIn("age", col_names)
        self.assertIn("category", col_names)

    def test_charts_generation(self):
        df = pd.DataFrame({
            "revenue": [100, 200, 150, 300, 250, 400, 350, 500],
            "profit": [10, 25, 18, 40, 30, 55, 45, 70],
            "dept": ["IT", "Sales", "IT", "HR", "Sales", "IT", "HR", "Sales"]
        })
        base = os.path.join(self.temp_dir.name, "chart_test")
        paths = _charts(df, base)
        self.assertGreater(len(paths), 0)
        for p in paths:
            self.assertTrue(os.path.exists(p))

    @patch("tools.data_analyst._insights", return_value="Strong upward trajectory detected.")
    def test_analyze_end_to_end(self, mock_insights):
        csv_path = os.path.join(self.temp_dir.name, "test_sales.csv")
        df = pd.DataFrame({
            "units": [10, 20, 30, 40, 50, 60, 70, 80, 90, 100],
            "price": [5, 5, 5, 5, 5, 6, 6, 6, 7, 8]
        })
        df.to_csv(csv_path, index=False)

        res = analyze(csv_path, question="Kya sales barh rahi hain?")
        self.assertIn("Data Intelligence Report Tayar", res)
        self.assertIn("Strong upward trajectory", res)

    def test_analyst_command(self):
        res_none = analyst_command("hello world")
        self.assertIsNone(res_none)

        res_no_path = analyst_command("analyze karo please")
        self.assertIn("File path bhi batao", res_no_path)


if __name__ == "__main__":
    unittest.main()
