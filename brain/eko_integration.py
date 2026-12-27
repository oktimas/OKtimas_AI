"""eko integration for OKTIMAS.

eko (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fellouai/eko

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EKO_URL',)
_EKO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EKO_ENDPOINT = _val
        break
_EKO_AVAILABLE = bool(_EKO_ENDPOINT)
_EKO_IMPORT_ERROR = None if _EKO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eko adapter"
)


_logger = logging.getLogger("oktimas.eko")


def is_eko_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EKO_AVAILABLE


def eko_memory_add(text: str, namespace: str = "eko") -> str:
    """Store a note in the OKTIMAS memory layer under the eko namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eko_memory_search(query: str, namespace: str = "eko", k: int = 3) -> list:
    """Search OKTIMAS memory for eko notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eko_get_info() -> dict:
    """Return eko integration info for discovery/registry."""
    return {
        "name": "eko",
        "repo": "https://github.com/fellouai/eko",
        "license": "unverified",
        "kind": "adapter",
        "available": _EKO_AVAILABLE,
        "load_error": _EKO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eko_available",
            "eko_memory_add",
            "eko_memory_search",
        ],
    }


__all__ = [
    "is_eko_available",
    "eko_memory_add",
    "eko_memory_search",
    "eko_get_info",
]

if _EKO_AVAILABLE:
    _logger.info("eko adapter configured")
else:
    _logger.debug("eko adapter not configured")
