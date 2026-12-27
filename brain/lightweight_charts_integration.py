"""Lightweight Charts integration for OKTIMAS.

Lightweight Charts (unverified) [512] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tradingview/lightweight-charts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIGHTWEIGHT_CHARTS_URL',)
_LIGHTWEIGHT_CHARTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIGHTWEIGHT_CHARTS_ENDPOINT = _val
        break
_LIGHTWEIGHT_CHARTS_AVAILABLE = bool(_LIGHTWEIGHT_CHARTS_ENDPOINT)
_LIGHTWEIGHT_CHARTS_IMPORT_ERROR = None if _LIGHTWEIGHT_CHARTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Lightweight Charts adapter"
)


_logger = logging.getLogger("oktimas.lightweight_charts")


def is_lightweight_charts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIGHTWEIGHT_CHARTS_AVAILABLE


def lightweight_charts_memory_add(text: str, namespace: str = "lightweight_charts") -> str:
    """Store a note in the OKTIMAS memory layer under the Lightweight Charts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lightweight_charts_memory_search(query: str, namespace: str = "lightweight_charts", k: int = 3) -> list:
    """Search OKTIMAS memory for Lightweight Charts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lightweight_charts_get_info() -> dict:
    """Return Lightweight Charts integration info for discovery/registry."""
    return {
        "name": "Lightweight Charts",
        "repo": "https://github.com/tradingview/lightweight-charts",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIGHTWEIGHT_CHARTS_AVAILABLE,
        "load_error": _LIGHTWEIGHT_CHARTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lightweight_charts_available",
            "lightweight_charts_memory_add",
            "lightweight_charts_memory_search",
        ],
    }


__all__ = [
    "is_lightweight_charts_available",
    "lightweight_charts_memory_add",
    "lightweight_charts_memory_search",
    "lightweight_charts_get_info",
]

if _LIGHTWEIGHT_CHARTS_AVAILABLE:
    _logger.info("Lightweight Charts adapter configured")
else:
    _logger.debug("Lightweight Charts adapter not configured")
