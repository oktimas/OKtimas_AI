"""agentos integration for OKTIMAS.

agentos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rivet-dev/agentos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTOS_URL',)
_AGENTOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTOS_ENDPOINT = _val
        break
_AGENTOS_AVAILABLE = bool(_AGENTOS_ENDPOINT)
_AGENTOS_IMPORT_ERROR = None if _AGENTOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentos adapter"
)


_logger = logging.getLogger("oktimas.agentos")


def is_agentos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTOS_AVAILABLE


def agentos_memory_add(text: str, namespace: str = "agentos") -> str:
    """Store a note in the OKTIMAS memory layer under the agentos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentos_memory_search(query: str, namespace: str = "agentos", k: int = 3) -> list:
    """Search OKTIMAS memory for agentos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentos_get_info() -> dict:
    """Return agentos integration info for discovery/registry."""
    return {
        "name": "agentos",
        "repo": "https://github.com/rivet-dev/agentos",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTOS_AVAILABLE,
        "load_error": _AGENTOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentos_available",
            "agentos_memory_add",
            "agentos_memory_search",
        ],
    }


__all__ = [
    "is_agentos_available",
    "agentos_memory_add",
    "agentos_memory_search",
    "agentos_get_info",
]

if _AGENTOS_AVAILABLE:
    _logger.info("agentos adapter configured")
else:
    _logger.debug("agentos adapter not configured")
