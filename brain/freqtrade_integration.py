"""Freqtrade integration for OKTIMAS.

Crypto trading bot; strategy inspection and dry-run hooks (no live trading).
https://github.com/freqtrade/freqtrade

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FREQTRADE_AVAILABLE = False
_FREQTRADE_IMPORT_ERROR = None
try:
    import freqtrade  # type: ignore
    _FREQTRADE_AVAILABLE = True
    _FREQTRADE_IMPORT_ERROR = None
except Exception as exc:
    _FREQTRADE_AVAILABLE = False
    _FREQTRADE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.freqtrade")
_ENV_REQUIRED = ()


def is_freqtrade_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FREQTRADE_AVAILABLE


def freqtrade_memory_add(text: str, namespace: str = "freqtrade") -> str:
    """Store a note in the OKTIMAS memory layer under the Freqtrade namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freqtrade_memory_search(query: str, namespace: str = "freqtrade", k: int = 3) -> list:
    """Search OKTIMAS memory for Freqtrade notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freqtrade_get_info() -> dict:
    """Return Freqtrade integration info for discovery/registry."""
    info = {
        "name": "Freqtrade",
        "repo": "https://github.com/freqtrade/freqtrade",
        "license": "GPL-3.0",
        "package": "freqtrade",
        "available": _FREQTRADE_AVAILABLE,
        "load_error": _FREQTRADE_IMPORT_ERROR,
        "capabilities": [
            "is_freqtrade_available",
            "freqtrade_memory_add",
            "freqtrade_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_freqtrade_available",
    "freqtrade_memory_add",
    "freqtrade_memory_search",
    "freqtrade_get_info",
]

if _FREQTRADE_AVAILABLE:
    _logger.info("Freqtrade integration loaded")
else:
    _logger.debug("Freqtrade not available - no-op bridge")
