"""CogACT integration for OKTIMAS.

CogACT (unverified) [520] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/CogACT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COGACT_URL',)
_COGACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COGACT_ENDPOINT = _val
        break
_COGACT_AVAILABLE = bool(_COGACT_ENDPOINT)
_COGACT_IMPORT_ERROR = None if _COGACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CogACT adapter"
)


_logger = logging.getLogger("oktimas.cogact")


def is_cogact_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COGACT_AVAILABLE


def cogact_memory_add(text: str, namespace: str = "cogact") -> str:
    """Store a note in the OKTIMAS memory layer under the CogACT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cogact_memory_search(query: str, namespace: str = "cogact", k: int = 3) -> list:
    """Search OKTIMAS memory for CogACT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cogact_get_info() -> dict:
    """Return CogACT integration info for discovery/registry."""
    return {
        "name": "CogACT",
        "repo": "https://github.com/microsoft/CogACT",
        "license": "unverified",
        "kind": "adapter",
        "available": _COGACT_AVAILABLE,
        "load_error": _COGACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cogact_available",
            "cogact_memory_add",
            "cogact_memory_search",
        ],
    }


__all__ = [
    "is_cogact_available",
    "cogact_memory_add",
    "cogact_memory_search",
    "cogact_get_info",
]

if _COGACT_AVAILABLE:
    _logger.info("CogACT adapter configured")
else:
    _logger.debug("CogACT adapter not configured")
