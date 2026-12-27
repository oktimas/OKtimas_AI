import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import os
import tempfile
import unittest
from unittest.mock import Mock, patch

from brain.approval_system import ApprovalSystem
from brain.tool_registry import TOOLS
from tools.trading_engine import TradingEngine


class PaperTradingTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.state_file = os.path.join(self.temp_dir.name, "paper.json")
        self.engine = TradingEngine(self.state_file, starting_cash="10000")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_buy_and_sell_update_virtual_cash_positions_and_history(self):
        buy_result = self.engine.buy("btcusdt", "0.1", price="10000")
        self.assertIn("No real order was placed", buy_result)
        self.assertEqual(self.engine.status()["cash"], "8999.0000")

        self.engine.sell("BTCUSDT", "0.04", price="12000")
        status = self.engine.status()
        self.assertEqual(status["cash"], "9478.52000")
        self.assertEqual(status["positions"]["BTCUSDT"]["quantity"], "0.06")
        self.assertEqual(len(self.engine.history()), 2)

        reloaded = TradingEngine(self.state_file)
        self.assertEqual(reloaded.status(), status)
        self.assertEqual(len(reloaded.history()), 2)

    def test_trade_rejects_invalid_and_unfunded_orders_without_writing(self):
        with self.assertRaises(ValueError):
            self.engine.buy("BTCUSDT", 0, price=10)
        with self.assertRaises(ValueError):
            self.engine.buy("BTC/USDT", 1, price=10)
        with self.assertRaises(ValueError):
            self.engine.buy("BTCUSDT", 100, price=1000)
        with self.assertRaises(ValueError):
            self.engine.sell("BTCUSDT", 1, price=10)

        self.assertEqual(self.engine.status()["trade_count"], 0)
        self.assertFalse(os.path.exists(self.state_file))

    def test_market_quote_uses_public_ticker_and_validates_response(self):
        response = Mock()
        response.json.return_value = {"price": "65000.25"}
        with patch("tools.trading_engine.requests.get", return_value=response) as get:
            self.assertEqual(self.engine._get_price("BTCUSDT").to_eng_string(), "65000.25")
        get.assert_called_once()
        self.assertEqual(
            get.call_args.args[0],
            "https://api.binance.com/api/v3/ticker/price",
        )

    def test_corrupt_saved_state_is_not_overwritten(self):
        with open(self.state_file, "w", encoding="utf-8") as state_file:
            state_file.write("{broken")
        with self.assertRaises(RuntimeError):
            TradingEngine(self.state_file)
        with open(self.state_file, "r", encoding="utf-8") as state_file:
            self.assertEqual(state_file.read(), "{broken")

    def test_agent_registry_exposes_paper_only_tools(self):
        names = {
            "paper_trade_buy",
            "paper_trade_sell",
            "paper_trade_status",
            "paper_trade_history",
            "paper_trade_quote",
        }
        self.assertTrue(names.issubset(TOOLS))
        self.assertTrue(all("paper" in TOOLS[name]["desc"].lower() for name in names))

    def test_virtual_trades_do_not_trigger_real_money_approval(self):
        approvals = ApprovalSystem()
        self.assertFalse(approvals.needs_approval("paper_trade_buy", "{'symbol': 'BTCUSDT'}"))
        self.assertFalse(approvals.needs_approval("paper_trade_sell", "{'symbol': 'BTCUSDT'}"))


if __name__ == "__main__":
    unittest.main()
