"""Freqtrade Tool tests for OKtimas."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.freqtrade_tool import FreqtradeTool


class FreqtradeToolTests(unittest.TestCase):
    def setUp(self):
        self.tool = FreqtradeTool()

    def test_config_paper_only(self):
        result = self.tool.validate_config()
        self.assertTrue(result["dry_run"])
        self.assertTrue(result["safe"])

    def test_force_dry_run(self):
        self.tool.config["dry_run"] = False
        result = self.tool.validate_config()
        self.assertTrue(result["dry_run"])

    def test_strategy_scaffold(self):
        out = self.tool.strategy_scaffold("TestStrat")
        self.assertIn("class TestStrat", out["code"])
        self.assertEqual(out["name"], "TestStrat")

    def test_backtest_hint(self):
        out = self.tool.backtest_hint("BTC/USDT")
        self.assertFalse(out["live"])
        self.assertEqual(out["mode"], "dry-run")


if __name__ == "__main__":
    unittest.main()
