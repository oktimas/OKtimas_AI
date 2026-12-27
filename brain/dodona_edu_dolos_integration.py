"""dodona-edu/dolos integration for OKTIMAS.

dodona-edu/dolos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dodona-edu/dolos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DODONA_EDU_DOLOS_URL',)
_DODONA_EDU_DOLOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DODONA_EDU_DOLOS_ENDPOINT = _val
        break
_DODONA_EDU_DOLOS_AVAILABLE = bool(_DODONA_EDU_DOLOS_ENDPOINT)
_DODONA_EDU_DOLOS_IMPORT_ERROR = None if _DODONA_EDU_DOLOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dodona-edu/dolos adapter"
)


_logger = logging.getLogger("oktimas.dodona_edu_dolos")


def is_dodona_edu_dolos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DODONA_EDU_DOLOS_AVAILABLE


def dodona_edu_dolos_memory_add(text: str, namespace: str = "dodona_edu_dolos") -> str:
    """Store a note in the OKTIMAS memory layer under the dodona-edu/dolos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dodona_edu_dolos_memory_search(query: str, namespace: str = "dodona_edu_dolos", k: int = 3) -> list:
    """Search OKTIMAS memory for dodona-edu/dolos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dodona_edu_dolos_get_info() -> dict:
    """Return dodona-edu/dolos integration info for discovery/registry."""
    return {
        "name": "dodona-edu/dolos",
        "repo": "https://github.com/dodona-edu/dolos",
        "license": "unverified",
        "kind": "adapter",
        "available": _DODONA_EDU_DOLOS_AVAILABLE,
        "load_error": _DODONA_EDU_DOLOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dodona_edu_dolos_available",
            "dodona_edu_dolos_memory_add",
            "dodona_edu_dolos_memory_search",
        ],
    }


__all__ = [
    "is_dodona_edu_dolos_available",
    "dodona_edu_dolos_memory_add",
    "dodona_edu_dolos_memory_search",
    "dodona_edu_dolos_get_info",
]

if _DODONA_EDU_DOLOS_AVAILABLE:
    _logger.info("dodona-edu/dolos adapter configured")
else:
    _logger.debug("dodona-edu/dolos adapter not configured")
