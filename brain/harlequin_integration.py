"""harlequin integration for OKTIMAS.

harlequin (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tconbeer/harlequin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARLEQUIN_URL',)
_HARLEQUIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARLEQUIN_ENDPOINT = _val
        break
_HARLEQUIN_AVAILABLE = bool(_HARLEQUIN_ENDPOINT)
_HARLEQUIN_IMPORT_ERROR = None if _HARLEQUIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the harlequin adapter"
)


_logger = logging.getLogger("oktimas.harlequin")


def is_harlequin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARLEQUIN_AVAILABLE


def harlequin_memory_add(text: str, namespace: str = "harlequin") -> str:
    """Store a note in the OKTIMAS memory layer under the harlequin namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harlequin_memory_search(query: str, namespace: str = "harlequin", k: int = 3) -> list:
    """Search OKTIMAS memory for harlequin notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harlequin_get_info() -> dict:
    """Return harlequin integration info for discovery/registry."""
    return {
        "name": "harlequin",
        "repo": "https://github.com/tconbeer/harlequin",
        "license": "unverified",
        "kind": "adapter",
        "available": _HARLEQUIN_AVAILABLE,
        "load_error": _HARLEQUIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harlequin_available",
            "harlequin_memory_add",
            "harlequin_memory_search",
        ],
    }


__all__ = [
    "is_harlequin_available",
    "harlequin_memory_add",
    "harlequin_memory_search",
    "harlequin_get_info",
]

if _HARLEQUIN_AVAILABLE:
    _logger.info("harlequin adapter configured")
else:
    _logger.debug("harlequin adapter not configured")
