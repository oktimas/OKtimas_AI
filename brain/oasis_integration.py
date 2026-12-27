"""oasis integration for OKTIMAS.

oasis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/camel-ai/oasis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OASIS_URL',)
_OASIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OASIS_ENDPOINT = _val
        break
_OASIS_AVAILABLE = bool(_OASIS_ENDPOINT)
_OASIS_IMPORT_ERROR = None if _OASIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oasis adapter"
)


_logger = logging.getLogger("oktimas.oasis")


def is_oasis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OASIS_AVAILABLE


def oasis_memory_add(text: str, namespace: str = "oasis") -> str:
    """Store a note in the OKTIMAS memory layer under the oasis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oasis_memory_search(query: str, namespace: str = "oasis", k: int = 3) -> list:
    """Search OKTIMAS memory for oasis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oasis_get_info() -> dict:
    """Return oasis integration info for discovery/registry."""
    return {
        "name": "oasis",
        "repo": "https://github.com/camel-ai/oasis",
        "license": "unverified",
        "kind": "adapter",
        "available": _OASIS_AVAILABLE,
        "load_error": _OASIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oasis_available",
            "oasis_memory_add",
            "oasis_memory_search",
        ],
    }


__all__ = [
    "is_oasis_available",
    "oasis_memory_add",
    "oasis_memory_search",
    "oasis_get_info",
]

if _OASIS_AVAILABLE:
    _logger.info("oasis adapter configured")
else:
    _logger.debug("oasis adapter not configured")
