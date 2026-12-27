# -*- coding: utf-8 -*-
from __future__ import annotations
import os, shutil, tempfile, unittest, json
_TMP = tempfile.mkdtemp(prefix="dataframe_test_")
os.environ["OKTIMAS_DATAFRAME_DIR"] = _TMP
from brain import dataframe_layer as df  # noqa: E402

ROWS = [
    {"name": "Ali", "age": 13, "city": "Lahore"},
    {"name": "Sara", "age": 14, "city": "Karachi"},
    {"name": "Omar", "age": 13, "city": "Lahore"},
]

class DataframeTests(unittest.TestCase):
    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(_TMP, ignore_errors=True)

    def test_check(self):
        r = df.tool_dataframe("check")
        self.assertTrue(r["ok"])
        self.assertIn("pandas", r["upstream"])

    def test_select(self):
        r = df.tool_dataframe("select", data=ROWS, columns="name,city")
        self.assertEqual(r["columns"], ["name", "city"])
        self.assertEqual(r["count"], 3)

    def test_filter_eq(self):
        r = df.tool_dataframe("filter", data=ROWS, column="city", filter_op="eq", value="Lahore")
        self.assertEqual(r["count"], 2)

    def test_filter_gt(self):
        r = df.tool_dataframe("filter", data=ROWS, column="age", filter_op="gt", value=13)
        self.assertEqual(r["count"], 1)
        self.assertEqual(r["rows"][0]["name"], "Sara")

    def test_sort(self):
        r = df.tool_dataframe("sort", data=ROWS, by="age", descending=True)
        self.assertEqual(r["rows"][0]["name"], "Sara")

    def test_groupby_count(self):
        r = df.tool_dataframe("groupby", data=ROWS, by="city", agg="count", column="name")
        by_city = {x["city"]: x["value"] for x in r["rows"]}
        self.assertEqual(by_city["Lahore"], 2)

    def test_groupby_mean(self):
        r = df.tool_dataframe("groupby", data=ROWS, by="city", agg="mean", column="age")
        lahore = [x for x in r["rows"] if x["city"] == "Lahore"][0]
        self.assertEqual(lahore["value"], 13.0)

    def test_describe(self):
        r = df.tool_dataframe("describe", data=ROWS)
        self.assertEqual(r["rows"], 3)
        self.assertIn("age", r["columns"])
        self.assertEqual(r["columns"]["age"]["min"], 13)

    def test_value_counts(self):
        r = df.tool_dataframe("value_counts", data=ROWS, column="city")
        self.assertEqual(r["counts"][0]["value"], "Lahore")

    def test_head(self):
        r = df.tool_dataframe("head", data=ROWS, n=2)
        self.assertEqual(r["count"], 2)

    def test_to_csv(self):
        r = df.tool_dataframe("to_csv", data=ROWS)
        self.assertIn("name,age,city", r["csv"])

    def test_bad_data(self):
        r = df.tool_dataframe("select", data="https://evil.test", columns="a")
        self.assertFalse(r["ok"])

    def test_bad_op(self):
        self.assertFalse(df.tool_dataframe("nope")["ok"])

    def test_clean_guard(self):
        self.assertFalse(df.clean("x")["ok"])
        self.assertTrue(df.clean("CLEAN ALL")["ok"])

    def test_command_handler(self):
        out = df.handle_dataframe_command("dataframe check")
        self.assertTrue(json.loads(out)["ok"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
