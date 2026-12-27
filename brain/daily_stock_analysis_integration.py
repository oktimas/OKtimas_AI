"""daily_stock_analysis integration for OKTIMAS.

daily_stock_analysis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zhulinsen/daily_stock_analysis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DAILY_STOCK_ANALYSIS_URL',)
_DAILY_STOCK_ANALYSIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DAILY_STOCK_ANALYSIS_ENDPOINT = _val
        break
_DAILY_STOCK_ANALYSIS_AVAILABLE = bool(_DAILY_STOCK_ANALYSIS_ENDPOINT)
_DAILY_STOCK_ANALYSIS_IMPORT_ERROR = None if _DAILY_STOCK_ANALYSIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the daily_stock_analysis adapter"
)


_logger = logging.getLogger("oktimas.daily_stock_analysis")


def is_daily_stock_analysis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DAILY_STOCK_ANALYSIS_AVAILABLE


def daily_stock_analysis_memory_add(text: str, namespace: str = "daily_stock_analysis") -> str:
    """Store a note in the OKTIMAS memory layer under the daily_stock_analysis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def daily_stock_analysis_memory_search(query: str, namespace: str = "daily_stock_analysis", k: int = 3) -> list:
    """Search OKTIMAS memory for daily_stock_analysis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def daily_stock_analysis_get_info() -> dict:
    """Return daily_stock_analysis integration info for discovery/registry."""
    return {
        "name": "daily_stock_analysis",
        "repo": "https://github.com/zhulinsen/daily_stock_analysis",
        "license": "unverified",
        "kind": "adapter",
        "available": _DAILY_STOCK_ANALYSIS_AVAILABLE,
        "load_error": _DAILY_STOCK_ANALYSIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_daily_stock_analysis_available",
            "daily_stock_analysis_memory_add",
            "daily_stock_analysis_memory_search",
        ],
    }


__all__ = [
    "is_daily_stock_analysis_available",
    "daily_stock_analysis_memory_add",
    "daily_stock_analysis_memory_search",
    "daily_stock_analysis_get_info",
]

if _DAILY_STOCK_ANALYSIS_AVAILABLE:
    _logger.info("daily_stock_analysis adapter configured")
else:
    _logger.debug("daily_stock_analysis adapter not configured")
