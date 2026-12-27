"""Infracost integration for OKTIMAS.

Infracost (unverified) [396] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/infracost/infracost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INFRACOST_URL',)
_INFRACOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INFRACOST_ENDPOINT = _val
        break
_INFRACOST_AVAILABLE = bool(_INFRACOST_ENDPOINT)
_INFRACOST_IMPORT_ERROR = None if _INFRACOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Infracost adapter"
)


_logger = logging.getLogger("oktimas.infracost")


def is_infracost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INFRACOST_AVAILABLE


def infracost_memory_add(text: str, namespace: str = "infracost") -> str:
    """Store a note in the OKTIMAS memory layer under the Infracost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def infracost_memory_search(query: str, namespace: str = "infracost", k: int = 3) -> list:
    """Search OKTIMAS memory for Infracost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def infracost_get_info() -> dict:
    """Return Infracost integration info for discovery/registry."""
    return {
        "name": "Infracost",
        "repo": "https://github.com/infracost/infracost",
        "license": "unverified",
        "kind": "adapter",
        "available": _INFRACOST_AVAILABLE,
        "load_error": _INFRACOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_infracost_available",
            "infracost_memory_add",
            "infracost_memory_search",
        ],
    }


__all__ = [
    "is_infracost_available",
    "infracost_memory_add",
    "infracost_memory_search",
    "infracost_get_info",
]

if _INFRACOST_AVAILABLE:
    _logger.info("Infracost adapter configured")
else:
    _logger.debug("Infracost adapter not configured")
