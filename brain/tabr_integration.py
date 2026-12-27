"""TabR integration for OKTIMAS.

TabR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yandex-research/tabular-dl-tabr

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABR_URL',)
_TABR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABR_ENDPOINT = _val
        break
_TABR_AVAILABLE = bool(_TABR_ENDPOINT)
_TABR_IMPORT_ERROR = None if _TABR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TabR adapter"
)


_logger = logging.getLogger("oktimas.tabr")


def is_tabr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABR_AVAILABLE


def tabr_memory_add(text: str, namespace: str = "tabr") -> str:
    """Store a note in the OKTIMAS memory layer under the TabR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabr_memory_search(query: str, namespace: str = "tabr", k: int = 3) -> list:
    """Search OKTIMAS memory for TabR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabr_get_info() -> dict:
    """Return TabR integration info for discovery/registry."""
    return {
        "name": "TabR",
        "repo": "https://github.com/yandex-research/tabular-dl-tabr",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABR_AVAILABLE,
        "load_error": _TABR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabr_available",
            "tabr_memory_add",
            "tabr_memory_search",
        ],
    }


__all__ = [
    "is_tabr_available",
    "tabr_memory_add",
    "tabr_memory_search",
    "tabr_get_info",
]

if _TABR_AVAILABLE:
    _logger.info("TabR adapter configured")
else:
    _logger.debug("TabR adapter not configured")
