"""hob integration for OKTIMAS.

hob (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FrigadeHQ/hob

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOB_URL',)
_HOB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOB_ENDPOINT = _val
        break
_HOB_AVAILABLE = bool(_HOB_ENDPOINT)
_HOB_IMPORT_ERROR = None if _HOB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hob adapter"
)


_logger = logging.getLogger("oktimas.hob")


def is_hob_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOB_AVAILABLE


def hob_memory_add(text: str, namespace: str = "hob") -> str:
    """Store a note in the OKTIMAS memory layer under the hob namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hob_memory_search(query: str, namespace: str = "hob", k: int = 3) -> list:
    """Search OKTIMAS memory for hob notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hob_get_info() -> dict:
    """Return hob integration info for discovery/registry."""
    return {
        "name": "hob",
        "repo": "https://github.com/FrigadeHQ/hob",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOB_AVAILABLE,
        "load_error": _HOB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hob_available",
            "hob_memory_add",
            "hob_memory_search",
        ],
    }


__all__ = [
    "is_hob_available",
    "hob_memory_add",
    "hob_memory_search",
    "hob_get_info",
]

if _HOB_AVAILABLE:
    _logger.info("hob adapter configured")
else:
    _logger.debug("hob adapter not configured")
