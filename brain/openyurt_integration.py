"""OpenYurt integration for OKTIMAS.

OpenYurt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openyurtio/openyurt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENYURT_URL',)
_OPENYURT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENYURT_ENDPOINT = _val
        break
_OPENYURT_AVAILABLE = bool(_OPENYURT_ENDPOINT)
_OPENYURT_IMPORT_ERROR = None if _OPENYURT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenYurt adapter"
)


_logger = logging.getLogger("oktimas.openyurt")


def is_openyurt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENYURT_AVAILABLE


def openyurt_memory_add(text: str, namespace: str = "openyurt") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenYurt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openyurt_memory_search(query: str, namespace: str = "openyurt", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenYurt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openyurt_get_info() -> dict:
    """Return OpenYurt integration info for discovery/registry."""
    return {
        "name": "OpenYurt",
        "repo": "https://github.com/openyurtio/openyurt",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENYURT_AVAILABLE,
        "load_error": _OPENYURT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openyurt_available",
            "openyurt_memory_add",
            "openyurt_memory_search",
        ],
    }


__all__ = [
    "is_openyurt_available",
    "openyurt_memory_add",
    "openyurt_memory_search",
    "openyurt_get_info",
]

if _OPENYURT_AVAILABLE:
    _logger.info("OpenYurt adapter configured")
else:
    _logger.debug("OpenYurt adapter not configured")
