"""tick-stock-panel integration for OKTIMAS.

tick-stock-panel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shy3130/tick-stock-panel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TICK_STOCK_PANEL_URL',)
_TICK_STOCK_PANEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TICK_STOCK_PANEL_ENDPOINT = _val
        break
_TICK_STOCK_PANEL_AVAILABLE = bool(_TICK_STOCK_PANEL_ENDPOINT)
_TICK_STOCK_PANEL_IMPORT_ERROR = None if _TICK_STOCK_PANEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tick-stock-panel adapter"
)


_logger = logging.getLogger("oktimas.tick_stock_panel")


def is_tick_stock_panel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TICK_STOCK_PANEL_AVAILABLE


def tick_stock_panel_memory_add(text: str, namespace: str = "tick_stock_panel") -> str:
    """Store a note in the OKTIMAS memory layer under the tick-stock-panel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tick_stock_panel_memory_search(query: str, namespace: str = "tick_stock_panel", k: int = 3) -> list:
    """Search OKTIMAS memory for tick-stock-panel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tick_stock_panel_get_info() -> dict:
    """Return tick-stock-panel integration info for discovery/registry."""
    return {
        "name": "tick-stock-panel",
        "repo": "https://github.com/shy3130/tick-stock-panel",
        "license": "unverified",
        "kind": "adapter",
        "available": _TICK_STOCK_PANEL_AVAILABLE,
        "load_error": _TICK_STOCK_PANEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tick_stock_panel_available",
            "tick_stock_panel_memory_add",
            "tick_stock_panel_memory_search",
        ],
    }


__all__ = [
    "is_tick_stock_panel_available",
    "tick_stock_panel_memory_add",
    "tick_stock_panel_memory_search",
    "tick_stock_panel_get_info",
]

if _TICK_STOCK_PANEL_AVAILABLE:
    _logger.info("tick-stock-panel adapter configured")
else:
    _logger.debug("tick-stock-panel adapter not configured")
