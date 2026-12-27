"""feynman integration for OKTIMAS.

feynman (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Companion-Inc/feynman

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FEYNMAN_URL',)
_FEYNMAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FEYNMAN_ENDPOINT = _val
        break
_FEYNMAN_AVAILABLE = bool(_FEYNMAN_ENDPOINT)
_FEYNMAN_IMPORT_ERROR = None if _FEYNMAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the feynman adapter"
)


_logger = logging.getLogger("oktimas.feynman")


def is_feynman_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FEYNMAN_AVAILABLE


def feynman_memory_add(text: str, namespace: str = "feynman") -> str:
    """Store a note in the OKTIMAS memory layer under the feynman namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def feynman_memory_search(query: str, namespace: str = "feynman", k: int = 3) -> list:
    """Search OKTIMAS memory for feynman notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def feynman_get_info() -> dict:
    """Return feynman integration info for discovery/registry."""
    return {
        "name": "feynman",
        "repo": "https://github.com/Companion-Inc/feynman",
        "license": "unverified",
        "kind": "adapter",
        "available": _FEYNMAN_AVAILABLE,
        "load_error": _FEYNMAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_feynman_available",
            "feynman_memory_add",
            "feynman_memory_search",
        ],
    }


__all__ = [
    "is_feynman_available",
    "feynman_memory_add",
    "feynman_memory_search",
    "feynman_get_info",
]

if _FEYNMAN_AVAILABLE:
    _logger.info("feynman adapter configured")
else:
    _logger.debug("feynman adapter not configured")
