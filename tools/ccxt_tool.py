"""CCXT Tool for OKtimas — crypto exchange data layer (read-only market data)."""
from __future__ import annotations

import warnings

# ccxt is a heavy package (~19 s to import in this environment) and it used to be
# imported at module import time, which every OKTIMAS startup paid.  It is now
# loaded on first use only (startup fix 2026-12-18).
_ccxt = None
_ccxt_checked = False

from brain import empire_kernel as ek


def _ccxt_module():
    """Import ccxt once, on first use; None when the package is missing."""
    global _ccxt, _ccxt_checked
    if not _ccxt_checked:
        _ccxt_checked = True
        try:
            import ccxt  # type: ignore
            _ccxt = ccxt
        except Exception:
            _ccxt = None
            warnings.warn("ccxt package not installed — CCXT tool runs in mock mode.")
    return _ccxt


def is_ccxt_available() -> bool:
    return _ccxt_module() is not None


def get_ccxt_status() -> str:
    return "🟢 CCXT available" if is_ccxt_available() else "⚪ CCXT not installed (mock mode)"


class CcxtTool:
    """CCXT integration layer for crypto exchange operations (paper/data only)."""

    def __init__(self, exchange_id: str = "binance") -> None:
        self.exchange_id = exchange_id
        self.exchange = None
        mod = _ccxt_module()
        if mod is not None:
            try:
                cls = getattr(mod, exchange_id, None)
                if cls is not None:
                    # Mock adapters instance ho sakte hain (callable nahi).
                    self.exchange = cls() if callable(cls) else cls
            except Exception:
                self.exchange = None

    def _ok(self, action: str, summary: str) -> None:
        ek.record_output("ccxt-tool", action, f"[ccxt] {summary}")

    def fetch_ticker(self, symbol: str) -> dict:
        if self.exchange is None:
            return {"symbol": symbol, "last": 0, "bid": 0, "ask": 0}
        t = self.exchange.fetch_ticker(symbol)
        self._ok("fetch-ticker", f"{symbol}: {t.get('last')}")
        return {"symbol": symbol, "last": t.get("last"), "bid": t.get("bid"), "ask": t.get("ask")}

    def fetch_ohlcv(self, symbol: str, timeframe: str = "1h", limit: int = 10) -> list:
        if self.exchange is None:
            return []
        rows = self.exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
        self._ok("fetch-ohlcv", f"{symbol} {timeframe} x{len(rows)}")
        return [
            {"timestamp": r[0], "open": r[1], "high": r[2], "low": r[3], "close": r[4], "volume": r[5]}
            for r in rows
        ]

    def fetch_balance(self) -> dict:
        if self.exchange is None:
            return {"total": {}, "free": {}, "used": {}}
        b = self.exchange.fetch_balance()
        self._ok("fetch-balance", "balance fetched")
        return {"total": b.get("total", {}), "free": b.get("free", {}), "used": b.get("used", {})}

    def create_market_buy_order(self, symbol: str, amount: float) -> dict:
        """BLOCKED live trading — paper-only policy. Returns simulated order."""
        self._ok("market-buy", f"BLOCKED live buy {symbol} — paper-only policy")
        return {"id": "PAPER", "symbol": symbol, "status": "blocked", "filled": 0, "remaining": amount}

    def create_market_sell_order(self, symbol: str, amount: float) -> dict:
        """BLOCKED live trading — paper-only policy. Returns simulated order."""
        self._ok("market-sell", f"BLOCKED live sell {symbol} — paper-only policy")
        return {"id": "PAPER", "symbol": symbol, "status": "blocked", "filled": 0, "remaining": amount}

    def load_markets(self) -> dict:
        if self.exchange is None:
            return {"symbols": [], "count": 0}
        m = self.exchange.load_markets()
        symbols = list(m.keys())
        self._ok("load-markets", f"{len(symbols)} markets")
        return {"symbols": symbols, "count": len(symbols)}

    def describe_exchange(self) -> dict:
        if self.exchange is None:
            return {"id": self.exchange_id, "name": self.exchange_id, "mode": "mock"}
        d = self.exchange.describe()
        self._ok("describe", f"{d.get('id')}")
        return {"id": d.get("id"), "name": d.get("name")}


_integration = None


def get_integration() -> CcxtTool:
    global _integration
    if _integration is None:
        _integration = CcxtTool()
    return _integration
