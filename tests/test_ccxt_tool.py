"""CCXT Tool tests for OKtimas."""
import os
import sys
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class CcxtToolTests(unittest.TestCase):
    """Tests for the CCXT trading tool integration."""

    def setUp(self):
        """Set up test fixtures."""
        # Mock the ccxt module to avoid actual API calls
        self.mock_ccxt = MagicMock()
        self.mock_ccxt.binance = type('binance', (), {
            'describe': lambda self=None: {'id': 'binance', 'name': 'binance'},
            'fetch_ticker': lambda self, symbol: {
                'last': 50000, 'bid': 49999, 'ask': 50001,
                'high': 51000, 'low': 49000, 'baseVolume': 1000,
                'timestamp': 1234567890, 'datetime': '2026-01-01T00:00:00Z'
            },
            'fetch_ohlcv': lambda self, symbol, timeframe, limit: [
                [1234567800000, 49000, 50000, 48000, 49500, 100],
                [1234567860000, 49500, 50500, 49200, 50000, 120]
            ][:max(1, int(limit))],
            'fetch_balance': lambda self: {
                'total': {'BTC': 1.5, 'USDT': 10000},
                'free': {'BTC': 1.0, 'USDT': 5000},
                'used': {'BTC': 0.5, 'USDT': 5000}
            },
            'create_market_buy_order': lambda self, symbol, amount: {
                'id': '12345', 'symbol': symbol, 'status': 'filled',
                'filled': amount, 'remaining': 0, 'average': 50000,
                'datetime': '2026-01-01T00:00:00Z', 'trades': 1
            },
            'create_market_sell_order': lambda self, symbol, amount: {
                'id': '12346', 'symbol': symbol, 'status': 'filled',
                'filled': amount, 'remaining': 0, 'average': 50000,
                'datetime': '2026-01-01T00:00:00Z', 'trades': 1
            },
            'load_markets': lambda self: {'BTC/USDT': {}},
        })()

        import importlib
        import tools.ccxt_tool as ccxt_tool_mod
        with patch.dict('sys.modules', {'ccxt': self.mock_ccxt}):
            importlib.reload(ccxt_tool_mod)
            self.tool = ccxt_tool_mod.CcxtTool(exchange_id='binance')
        # restore original module state for other tests
        importlib.reload(ccxt_tool_mod)
    
    def test_init(self):
        """Test tool initialization."""
        self.assertIsNotNone(self.tool.exchange)
        self.assertEqual(self.tool.exchange_id, 'binance')
    
    def test_fetch_ticker(self):
        """Test fetching ticker price."""
        ticker = self.tool.fetch_ticker('BTC/USDT')
        self.assertIn('symbol', ticker)
        self.assertIn('last', ticker)
        self.assertIn('bid', ticker)
        self.assertIn('ask', ticker)
    
    def test_fetch_ohlcv(self):
        """Test fetching OHLCV data."""
        ohlcv = self.tool.fetch_ohlcv('BTC/USDT', '1h', limit=5)
        self.assertIsInstance(ohlcv, list)
        self.assertGreater(len(ohlcv), 0)
        candle = ohlcv[0]
        self.assertIn('timestamp', candle)
        self.assertIn('open', candle)
        self.assertIn('high', candle)
        self.assertIn('low', candle)
        self.assertIn('close', candle)
        self.assertIn('volume', candle)
    
    def test_fetch_balance(self):
        """Test fetching balance."""
        balance = self.tool.fetch_balance()
        self.assertIn('total', balance)
        self.assertIn('free', balance)
        self.assertIn('used', balance)
    
    def test_create_market_buy_order(self):
        """Test creating a market buy order."""
        order = self.tool.create_market_buy_order('BTC/USDT', 0.1)
        self.assertIn('id', order)
        self.assertIn('symbol', order)
        self.assertEqual(order['symbol'], 'BTC/USDT')
    
    def test_create_market_sell_order(self):
        """Test creating a market sell order."""
        order = self.tool.create_market_sell_order('BTC/USDT', 0.1)
        self.assertIn('id', order)
        self.assertIn('symbol', order)
        self.assertEqual(order['symbol'], 'BTC/USDT')
    
    def test_load_markets(self):
        """Test loading markets."""
        markets = self.tool.load_markets()
        self.assertIn('symbols', markets)
        self.assertIn('count', markets)
    
    def test_describe_exchange(self):
        """Test describing the exchange."""
        description = self.tool.describe_exchange()
        self.assertIn('id', description)
        self.assertIn('name', description)
        self.assertEqual(description['id'], 'binance')


if __name__ == '__main__':
    unittest.main()