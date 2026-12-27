"""agenticos integration for OKTIMAS.

agenticos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vstorm-co/agenticos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTICOS_URL',)
_AGENTICOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTICOS_ENDPOINT = _val
        break
_AGENTICOS_AVAILABLE = bool(_AGENTICOS_ENDPOINT)
_AGENTICOS_IMPORT_ERROR = None if _AGENTICOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agenticos adapter"
)


_logger = logging.getLogger("oktimas.agenticos")


def is_agenticos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTICOS_AVAILABLE


def agenticos_memory_add(text: str, namespace: str = "agenticos") -> str:
    """Store a note in the OKTIMAS memory layer under the agenticos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agenticos_memory_search(query: str, namespace: str = "agenticos", k: int = 3) -> list:
    """Search OKTIMAS memory for agenticos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agenticos_get_info() -> dict:
    """Return agenticos integration info for discovery/registry."""
    return {
        "name": "agenticos",
        "repo": "https://github.com/vstorm-co/agenticos",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTICOS_AVAILABLE,
        "load_error": _AGENTICOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agenticos_available",
            "agenticos_memory_add",
            "agenticos_memory_search",
        ],
    }


__all__ = [
    "is_agenticos_available",
    "agenticos_memory_add",
    "agenticos_memory_search",
    "agenticos_get_info",
]

if _AGENTICOS_AVAILABLE:
    _logger.info("agenticos adapter configured")
else:
    _logger.debug("agenticos adapter not configured")
