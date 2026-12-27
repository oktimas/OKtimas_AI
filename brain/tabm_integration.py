"""TabM integration for OKTIMAS.

TabM (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yandex-research/tabm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TABM_URL',)
_TABM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABM_ENDPOINT = _val
        break
_TABM_AVAILABLE = bool(_TABM_ENDPOINT)
_TABM_IMPORT_ERROR = None if _TABM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TabM adapter"
)


_logger = logging.getLogger("oktimas.tabm")


def is_tabm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABM_AVAILABLE


def tabm_memory_add(text: str, namespace: str = "tabm") -> str:
    """Store a note in the OKTIMAS memory layer under the TabM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tabm_memory_search(query: str, namespace: str = "tabm", k: int = 3) -> list:
    """Search OKTIMAS memory for TabM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tabm_get_info() -> dict:
    """Return TabM integration info for discovery/registry."""
    return {
        "name": "TabM",
        "repo": "https://github.com/yandex-research/tabm",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABM_AVAILABLE,
        "load_error": _TABM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tabm_available",
            "tabm_memory_add",
            "tabm_memory_search",
        ],
    }


__all__ = [
    "is_tabm_available",
    "tabm_memory_add",
    "tabm_memory_search",
    "tabm_get_info",
]

if _TABM_AVAILABLE:
    _logger.info("TabM adapter configured")
else:
    _logger.debug("TabM adapter not configured")
