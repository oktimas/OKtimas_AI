"""intelowlproject/IntelOwl integration for OKTIMAS.

intelowlproject/IntelOwl (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/intelowlproject/IntelOwl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INTELOWLPROJECT_INTELOWL_URL',)
_INTELOWLPROJECT_INTELOWL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INTELOWLPROJECT_INTELOWL_ENDPOINT = _val
        break
_INTELOWLPROJECT_INTELOWL_AVAILABLE = bool(_INTELOWLPROJECT_INTELOWL_ENDPOINT)
_INTELOWLPROJECT_INTELOWL_IMPORT_ERROR = None if _INTELOWLPROJECT_INTELOWL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the intelowlproject/IntelOwl adapter"
)


_logger = logging.getLogger("oktimas.intelowlproject_intelowl")


def is_intelowlproject_intelowl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INTELOWLPROJECT_INTELOWL_AVAILABLE


def intelowlproject_intelowl_memory_add(text: str, namespace: str = "intelowlproject_intelowl") -> str:
    """Store a note in the OKTIMAS memory layer under the intelowlproject/IntelOwl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def intelowlproject_intelowl_memory_search(query: str, namespace: str = "intelowlproject_intelowl", k: int = 3) -> list:
    """Search OKTIMAS memory for intelowlproject/IntelOwl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def intelowlproject_intelowl_get_info() -> dict:
    """Return intelowlproject/IntelOwl integration info for discovery/registry."""
    return {
        "name": "intelowlproject/IntelOwl",
        "repo": "https://github.com/intelowlproject/IntelOwl",
        "license": "unverified",
        "kind": "adapter",
        "available": _INTELOWLPROJECT_INTELOWL_AVAILABLE,
        "load_error": _INTELOWLPROJECT_INTELOWL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_intelowlproject_intelowl_available",
            "intelowlproject_intelowl_memory_add",
            "intelowlproject_intelowl_memory_search",
        ],
    }


__all__ = [
    "is_intelowlproject_intelowl_available",
    "intelowlproject_intelowl_memory_add",
    "intelowlproject_intelowl_memory_search",
    "intelowlproject_intelowl_get_info",
]

if _INTELOWLPROJECT_INTELOWL_AVAILABLE:
    _logger.info("intelowlproject/IntelOwl adapter configured")
else:
    _logger.debug("intelowlproject/IntelOwl adapter not configured")
