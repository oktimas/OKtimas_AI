"""Portfolio Performance integration for OKTIMAS.

Portfolio Performance (unverified) [582] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/portfolio-performance/portfolio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PORTFOLIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PORTFOLIO_ENDPOINT = _val
        break
_PORTFOLIO_AVAILABLE = bool(_PORTFOLIO_ENDPOINT)
_PORTFOLIO_IMPORT_ERROR = None if _PORTFOLIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Portfolio Performance adapter"
)


_logger = logging.getLogger("oktimas.portfolio")


def is_portfolio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PORTFOLIO_AVAILABLE


def portfolio_memory_add(text: str, namespace: str = "portfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the Portfolio Performance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def portfolio_memory_search(query: str, namespace: str = "portfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for Portfolio Performance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def portfolio_get_info() -> dict:
    """Return Portfolio Performance integration info for discovery/registry."""
    return {
        "name": "Portfolio Performance",
        "repo": "https://github.com/portfolio-performance/portfolio",
        "license": "unverified",
        "kind": "adapter",
        "available": _PORTFOLIO_AVAILABLE,
        "load_error": _PORTFOLIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_portfolio_available",
            "portfolio_memory_add",
            "portfolio_memory_search",
        ],
    }


__all__ = [
    "is_portfolio_available",
    "portfolio_memory_add",
    "portfolio_memory_search",
    "portfolio_get_info",
]

if _PORTFOLIO_AVAILABLE:
    _logger.info("Portfolio Performance adapter configured")
else:
    _logger.debug("Portfolio Performance adapter not configured")
