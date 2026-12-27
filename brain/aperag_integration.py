"""ApeRAG integration for OKTIMAS.

ApeRAG (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apecloud/ApeRAG

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APERAG_URL',)
_APERAG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APERAG_ENDPOINT = _val
        break
_APERAG_AVAILABLE = bool(_APERAG_ENDPOINT)
_APERAG_IMPORT_ERROR = None if _APERAG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ApeRAG adapter"
)


_logger = logging.getLogger("oktimas.aperag")


def is_aperag_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APERAG_AVAILABLE


def aperag_memory_add(text: str, namespace: str = "aperag") -> str:
    """Store a note in the OKTIMAS memory layer under the ApeRAG namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aperag_memory_search(query: str, namespace: str = "aperag", k: int = 3) -> list:
    """Search OKTIMAS memory for ApeRAG notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aperag_get_info() -> dict:
    """Return ApeRAG integration info for discovery/registry."""
    return {
        "name": "ApeRAG",
        "repo": "https://github.com/apecloud/ApeRAG",
        "license": "unverified",
        "kind": "adapter",
        "available": _APERAG_AVAILABLE,
        "load_error": _APERAG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aperag_available",
            "aperag_memory_add",
            "aperag_memory_search",
        ],
    }


__all__ = [
    "is_aperag_available",
    "aperag_memory_add",
    "aperag_memory_search",
    "aperag_get_info",
]

if _APERAG_AVAILABLE:
    _logger.info("ApeRAG adapter configured")
else:
    _logger.debug("ApeRAG adapter not configured")
