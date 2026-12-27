"""OKTIMAS tools package — lazy exports.

Why lazy (2026-12-18 startup fix): the tools below wrap heavy third-party
libraries (ccxt, freqtrade, nautilus_trader, lean, hummingbot, backtrader,
backtesting, jesse, vectorbt, ml4t, pysystemtrade, quantstats).  Importing them
all in this `__init__` meant *any* `import tools.<module>` — including the tool
registry's eager wiring — paid for every one of them.  Measured: `import tools`
cost 13 s before this change.

The names are still importable exactly as before (`from tools import ClockTool`),
because PEP 562 module ``__getattr__`` resolves them on first access.
"""
from __future__ import annotations

import importlib

# public name -> (module, attribute)
_EXPORTS = {
    "ClockTool": (".clock", "ClockTool"),
    "CcxtTool": (".ccxt_tool", "CcxtTool"),
    "FreqtradeTool": (".freqtrade_tool", "FreqtradeTool"),

    "QuantstatsTool": (".quantstats_tool", "QuantstatsTool"),
    "search_web": ("brain.web_search", "search_web"),
}

__all__ = sorted(_EXPORTS)


def __getattr__(name: str):
    """Resolve a public tool class on first access (PEP 562)."""
    try:
        module_name, attr = _EXPORTS[name]
    except KeyError:
        raise AttributeError("module 'tools' has no attribute %r" % name) from None
    if module_name.startswith("."):
        module = importlib.import_module(module_name, __name__)
    else:
        module = importlib.import_module(module_name)
    value = getattr(module, attr)
    globals()[name] = value  # cache: the next access is a plain attribute lookup
    return value


def __dir__():
    return sorted(set(list(globals()) + __all__))
