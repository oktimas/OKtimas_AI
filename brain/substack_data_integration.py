"""Substack Data integration for OKTIMAS.

Substack Data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/6m1w/substack_performance_data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SUBSTACK_DATA_URL',)
_SUBSTACK_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBSTACK_DATA_ENDPOINT = _val
        break
_SUBSTACK_DATA_AVAILABLE = bool(_SUBSTACK_DATA_ENDPOINT)
_SUBSTACK_DATA_IMPORT_ERROR = None if _SUBSTACK_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Substack Data adapter"
)


_logger = logging.getLogger("oktimas.substack_data")


def is_substack_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBSTACK_DATA_AVAILABLE


def substack_data_memory_add(text: str, namespace: str = "substack_data") -> str:
    """Store a note in the OKTIMAS memory layer under the Substack Data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def substack_data_memory_search(query: str, namespace: str = "substack_data", k: int = 3) -> list:
    """Search OKTIMAS memory for Substack Data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def substack_data_get_info() -> dict:
    """Return Substack Data integration info for discovery/registry."""
    return {
        "name": "Substack Data",
        "repo": "https://github.com/6m1w/substack_performance_data",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBSTACK_DATA_AVAILABLE,
        "load_error": _SUBSTACK_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_substack_data_available",
            "substack_data_memory_add",
            "substack_data_memory_search",
        ],
    }


__all__ = [
    "is_substack_data_available",
    "substack_data_memory_add",
    "substack_data_memory_search",
    "substack_data_get_info",
]

if _SUBSTACK_DATA_AVAILABLE:
    _logger.info("Substack Data adapter configured")
else:
    _logger.debug("Substack Data adapter not configured")
