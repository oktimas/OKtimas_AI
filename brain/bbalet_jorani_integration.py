"""bbalet/jorani integration for OKTIMAS.

bbalet/jorani (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bbalet/jorani

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BBALET_JORANI_URL',)
_BBALET_JORANI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BBALET_JORANI_ENDPOINT = _val
        break
_BBALET_JORANI_AVAILABLE = bool(_BBALET_JORANI_ENDPOINT)
_BBALET_JORANI_IMPORT_ERROR = None if _BBALET_JORANI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bbalet/jorani adapter"
)


_logger = logging.getLogger("oktimas.bbalet_jorani")


def is_bbalet_jorani_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BBALET_JORANI_AVAILABLE


def bbalet_jorani_memory_add(text: str, namespace: str = "bbalet_jorani") -> str:
    """Store a note in the OKTIMAS memory layer under the bbalet/jorani namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bbalet_jorani_memory_search(query: str, namespace: str = "bbalet_jorani", k: int = 3) -> list:
    """Search OKTIMAS memory for bbalet/jorani notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bbalet_jorani_get_info() -> dict:
    """Return bbalet/jorani integration info for discovery/registry."""
    return {
        "name": "bbalet/jorani",
        "repo": "https://github.com/bbalet/jorani",
        "license": "unverified",
        "kind": "adapter",
        "available": _BBALET_JORANI_AVAILABLE,
        "load_error": _BBALET_JORANI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bbalet_jorani_available",
            "bbalet_jorani_memory_add",
            "bbalet_jorani_memory_search",
        ],
    }


__all__ = [
    "is_bbalet_jorani_available",
    "bbalet_jorani_memory_add",
    "bbalet_jorani_memory_search",
    "bbalet_jorani_get_info",
]

if _BBALET_JORANI_AVAILABLE:
    _logger.info("bbalet/jorani adapter configured")
else:
    _logger.debug("bbalet/jorani adapter not configured")
