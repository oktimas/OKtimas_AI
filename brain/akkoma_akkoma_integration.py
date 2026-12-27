"""akkoma/Akkoma integration for OKTIMAS.

akkoma/Akkoma (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/akkoma/Akkoma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AKKOMA_AKKOMA_URL',)
_AKKOMA_AKKOMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AKKOMA_AKKOMA_ENDPOINT = _val
        break
_AKKOMA_AKKOMA_AVAILABLE = bool(_AKKOMA_AKKOMA_ENDPOINT)
_AKKOMA_AKKOMA_IMPORT_ERROR = None if _AKKOMA_AKKOMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the akkoma/Akkoma adapter"
)


_logger = logging.getLogger("oktimas.akkoma_akkoma")


def is_akkoma_akkoma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AKKOMA_AKKOMA_AVAILABLE


def akkoma_akkoma_memory_add(text: str, namespace: str = "akkoma_akkoma") -> str:
    """Store a note in the OKTIMAS memory layer under the akkoma/Akkoma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def akkoma_akkoma_memory_search(query: str, namespace: str = "akkoma_akkoma", k: int = 3) -> list:
    """Search OKTIMAS memory for akkoma/Akkoma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def akkoma_akkoma_get_info() -> dict:
    """Return akkoma/Akkoma integration info for discovery/registry."""
    return {
        "name": "akkoma/Akkoma",
        "repo": "https://github.com/akkoma/Akkoma",
        "license": "unverified",
        "kind": "adapter",
        "available": _AKKOMA_AKKOMA_AVAILABLE,
        "load_error": _AKKOMA_AKKOMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_akkoma_akkoma_available",
            "akkoma_akkoma_memory_add",
            "akkoma_akkoma_memory_search",
        ],
    }


__all__ = [
    "is_akkoma_akkoma_available",
    "akkoma_akkoma_memory_add",
    "akkoma_akkoma_memory_search",
    "akkoma_akkoma_get_info",
]

if _AKKOMA_AKKOMA_AVAILABLE:
    _logger.info("akkoma/Akkoma adapter configured")
else:
    _logger.debug("akkoma/Akkoma adapter not configured")
