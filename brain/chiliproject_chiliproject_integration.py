"""chiliproject/chiliproject integration for OKTIMAS.

chiliproject/chiliproject (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chiliproject/chiliproject

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHILIPROJECT_CHILIPROJECT_URL',)
_CHILIPROJECT_CHILIPROJECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHILIPROJECT_CHILIPROJECT_ENDPOINT = _val
        break
_CHILIPROJECT_CHILIPROJECT_AVAILABLE = bool(_CHILIPROJECT_CHILIPROJECT_ENDPOINT)
_CHILIPROJECT_CHILIPROJECT_IMPORT_ERROR = None if _CHILIPROJECT_CHILIPROJECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chiliproject/chiliproject adapter"
)


_logger = logging.getLogger("oktimas.chiliproject_chiliproject")


def is_chiliproject_chiliproject_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHILIPROJECT_CHILIPROJECT_AVAILABLE


def chiliproject_chiliproject_memory_add(text: str, namespace: str = "chiliproject_chiliproject") -> str:
    """Store a note in the OKTIMAS memory layer under the chiliproject/chiliproject namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chiliproject_chiliproject_memory_search(query: str, namespace: str = "chiliproject_chiliproject", k: int = 3) -> list:
    """Search OKTIMAS memory for chiliproject/chiliproject notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chiliproject_chiliproject_get_info() -> dict:
    """Return chiliproject/chiliproject integration info for discovery/registry."""
    return {
        "name": "chiliproject/chiliproject",
        "repo": "https://github.com/chiliproject/chiliproject",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHILIPROJECT_CHILIPROJECT_AVAILABLE,
        "load_error": _CHILIPROJECT_CHILIPROJECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chiliproject_chiliproject_available",
            "chiliproject_chiliproject_memory_add",
            "chiliproject_chiliproject_memory_search",
        ],
    }


__all__ = [
    "is_chiliproject_chiliproject_available",
    "chiliproject_chiliproject_memory_add",
    "chiliproject_chiliproject_memory_search",
    "chiliproject_chiliproject_get_info",
]

if _CHILIPROJECT_CHILIPROJECT_AVAILABLE:
    _logger.info("chiliproject/chiliproject adapter configured")
else:
    _logger.debug("chiliproject/chiliproject adapter not configured")
