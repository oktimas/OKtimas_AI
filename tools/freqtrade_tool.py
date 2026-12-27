"""Freqtrade Tool for OKtimas — trading-bot reference layer (paper-only)."""
from __future__ import annotations

import warnings

try:
    import freqtrade  # type: ignore
    _FREQTRADE_AVAILABLE = True
except Exception:
    _FREQTRADE_AVAILABLE = False
    warnings.warn("freqtrade package not installed — Freqtrade tool runs in reference mode.")

from brain import empire_kernel as ek


def is_freqtrade_available() -> bool:
    return _FREQTRADE_AVAILABLE


def get_freqtrade_status() -> str:
    return "🟢 Freqtrade available" if _FREQTRADE_AVAILABLE else "⚪ Freqtrade not installed (reference mode)"


class FreqtradeTool:
    """Freqtrade integration layer — strategy scaffolding, paper-trading only."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {
            "max_open_trades": 3,
            "stake_currency": "USDT",
            "dry_run": True,  # HARD: paper-only
            "dry_run_wallet": 10000,
            "exchange": {"name": "binance", "key": "", "secret": ""},
        }

    def _ok(self, action: str, summary: str) -> None:
        ek.record_output("freqtrade-tool", action, f"[freqtrade] {summary}")

    def validate_config(self) -> dict:
        """Ensure config is paper-only safe."""
        if not self.config.get("dry_run", False):
            self.config["dry_run"] = True
            self._ok("validate-config", "FORCED dry_run=True — live trading not allowed")
        self._ok("validate-config", "config OK (paper-only)")
        return {"dry_run": self.config["dry_run"], "safe": True}

    def strategy_scaffold(self, name: str) -> dict:
        """Generate a minimal strategy class skeleton."""
        code = f'''
class {name}(IStrategy):
    INTERFACE_VERSION = 3
    timeframe = "1h"
    def populate_indicators(self, dataframe, metadata):
        return dataframe
    def populate_entry_trend(self, dataframe, metadata):
        return dataframe
    def populate_exit_trend(self, dataframe, metadata):
        return dataframe
'''
        self._ok("strategy-scaffold", f"generated {name}")
        return {"name": name, "code": code.strip(), "note": "paper-only scaffold"}

    def backtest_hint(self, pair: str) -> dict:
        self._ok("backtest-hint", f"backtest hint for {pair}")
        return {"pair": pair, "mode": "dry-run", "engine": "freqtrade", "live": False}


_integration = None


def get_integration() -> FreqtradeTool:
    global _integration
    if _integration is None:
        _integration = FreqtradeTool()
    return _integration
