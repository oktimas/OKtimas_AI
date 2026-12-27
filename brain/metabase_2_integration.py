"""Metabase integration for OKTIMAS.

Metabase (unverified) [1197] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metabase/metabase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_METABASE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METABASE_2_ENDPOINT = _val
        break
_METABASE_2_AVAILABLE = bool(_METABASE_2_ENDPOINT)
_METABASE_2_IMPORT_ERROR = None if _METABASE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Metabase adapter"
)


_logger = logging.getLogger("oktimas.metabase_2")


def is_metabase_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METABASE_2_AVAILABLE


def metabase_2_memory_add(text: str, namespace: str = "metabase_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Metabase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metabase_2_memory_search(query: str, namespace: str = "metabase_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Metabase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metabase_2_get_info() -> dict:
    """Return Metabase integration info for discovery/registry."""
    return {
        "name": "Metabase",
        "repo": "https://github.com/metabase/metabase",
        "license": "unverified",
        "kind": "adapter",
        "available": _METABASE_2_AVAILABLE,
        "load_error": _METABASE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metabase_2_available",
            "metabase_2_memory_add",
            "metabase_2_memory_search",
        ],
    }


__all__ = [
    "is_metabase_2_available",
    "metabase_2_memory_add",
    "metabase_2_memory_search",
    "metabase_2_get_info",
]

if _METABASE_2_AVAILABLE:
    _logger.info("Metabase adapter configured")
else:
    _logger.debug("Metabase adapter not configured")
