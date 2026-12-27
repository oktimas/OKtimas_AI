import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import unittest
from unittest.mock import Mock, patch

from tools.trading_pro import (
    sma,
    ema,
    rsi,
    atr,
    macd,
    bollinger_bands,
    fibonacci_levels,
    signal,
    position_size,
    backtest,
    analyze,
)


class TradingProV100Tests(unittest.TestCase):
    def setUp(self):
        # Sample deterministic price series
        self.prices = [100.0 + i * 0.5 for i in range(50)]
        self.mock_klines = [
            {"open": p - 0.2, "high": p + 1.0, "low": p - 1.0, "close": p, "volume": 1000.0, "time": i * 3600000}
            for i, p in enumerate(self.prices)
        ]

    def test_sma_and_ema_calculation(self):
        s = sma(self.prices, 10)
        e = ema(self.prices, 10)
        self.assertIsNotNone(s)
        self.assertIsNotNone(e)
        self.assertTrue(s > 0)
        self.assertTrue(e > 0)

    def test_rsi_calculation(self):
        r = rsi(self.prices, 14)
        self.assertIsNotNone(r)
        self.assertTrue(0 <= r <= 100)

    def test_macd_calculation(self):
        m = macd(self.prices, fast=12, slow=26, signal_period=9)
        self.assertIsNotNone(m)
        self.assertIn("macd", m)
        self.assertIn("signal", m)
        self.assertIn("histogram", m)

    def test_bollinger_bands(self):
        bb = bollinger_bands(self.prices, 20, 2.0)
        self.assertIsNotNone(bb)
        self.assertTrue(bb["upper"] > bb["middle"] > bb["lower"])
        self.assertTrue(bb["bandwidth_pct"] > 0)

    def test_fibonacci_levels(self):
        fib = fibonacci_levels(self.mock_klines)
        self.assertIsNotNone(fib)
        self.assertTrue(fib["high"] > fib["fib_618"] > fib["low"])

    def test_signal_and_position_size_flow(self):
        with patch("tools.trading_pro.get_klines", return_value=self.mock_klines):
            sig = signal("BTCUSDT", "1h")
            self.assertEqual(sig["symbol"], "BTCUSDT")
            self.assertIn("action", sig)
            self.assertIn("tp_targets", sig)

            pos = position_size(10000, sig["price"], sig["stop_loss"], 2.0)
            self.assertTrue(pos["qty"] > 0)
            self.assertEqual(pos["risk_usd"], 200.0)

    def test_analyze_generates_comprehensive_dossier(self):
        with patch("tools.trading_pro.get_klines", return_value=self.mock_klines):
            report = analyze("BTCUSDT", "1h", 10000)
            self.assertIn("OKTIMAS QUANTITATIVE MARKET REPORT v100", report)
            self.assertIn("Execution Trade Plan", report)
            self.assertIn("Fibonacci Pivots", report)


if __name__ == "__main__":
    unittest.main()
