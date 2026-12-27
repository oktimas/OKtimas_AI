"""askimo integration for OKTIMAS.

askimo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/askimo-ai/askimo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASKIMO_URL',)
_ASKIMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASKIMO_ENDPOINT = _val
        break
_ASKIMO_AVAILABLE = bool(_ASKIMO_ENDPOINT)
_ASKIMO_IMPORT_ERROR = None if _ASKIMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the askimo adapter"
)


_logger = logging.getLogger("oktimas.askimo")


def is_askimo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASKIMO_AVAILABLE


def askimo_memory_add(text: str, namespace: str = "askimo") -> str:
    """Store a note in the OKTIMAS memory layer under the askimo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def askimo_memory_search(query: str, namespace: str = "askimo", k: int = 3) -> list:
    """Search OKTIMAS memory for askimo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def askimo_get_info() -> dict:
    """Return askimo integration info for discovery/registry."""
    return {
        "name": "askimo",
        "repo": "https://github.com/askimo-ai/askimo",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASKIMO_AVAILABLE,
        "load_error": _ASKIMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_askimo_available",
            "askimo_memory_add",
            "askimo_memory_search",
        ],
    }


__all__ = [
    "is_askimo_available",
    "askimo_memory_add",
    "askimo_memory_search",
    "askimo_get_info",
]

if _ASKIMO_AVAILABLE:
    _logger.info("askimo adapter configured")
else:
    _logger.debug("askimo adapter not configured")
