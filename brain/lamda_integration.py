"""lamda integration for OKTIMAS.

lamda (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firerpa/lamda

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LAMDA_URL',)
_LAMDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LAMDA_ENDPOINT = _val
        break
_LAMDA_AVAILABLE = bool(_LAMDA_ENDPOINT)
_LAMDA_IMPORT_ERROR = None if _LAMDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lamda adapter"
)


_logger = logging.getLogger("oktimas.lamda")


def is_lamda_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LAMDA_AVAILABLE


def lamda_memory_add(text: str, namespace: str = "lamda") -> str:
    """Store a note in the OKTIMAS memory layer under the lamda namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lamda_memory_search(query: str, namespace: str = "lamda", k: int = 3) -> list:
    """Search OKTIMAS memory for lamda notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lamda_get_info() -> dict:
    """Return lamda integration info for discovery/registry."""
    return {
        "name": "lamda",
        "repo": "https://github.com/firerpa/lamda",
        "license": "unverified",
        "kind": "adapter",
        "available": _LAMDA_AVAILABLE,
        "load_error": _LAMDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lamda_available",
            "lamda_memory_add",
            "lamda_memory_search",
        ],
    }


__all__ = [
    "is_lamda_available",
    "lamda_memory_add",
    "lamda_memory_search",
    "lamda_get_info",
]

if _LAMDA_AVAILABLE:
    _logger.info("lamda adapter configured")
else:
    _logger.debug("lamda adapter not configured")
