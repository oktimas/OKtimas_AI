"""dodona-edu/dodona integration for OKTIMAS.

dodona-edu/dodona (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dodona-edu/dodona

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DODONA_EDU_DODONA_URL',)
_DODONA_EDU_DODONA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DODONA_EDU_DODONA_ENDPOINT = _val
        break
_DODONA_EDU_DODONA_AVAILABLE = bool(_DODONA_EDU_DODONA_ENDPOINT)
_DODONA_EDU_DODONA_IMPORT_ERROR = None if _DODONA_EDU_DODONA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dodona-edu/dodona adapter"
)


_logger = logging.getLogger("oktimas.dodona_edu_dodona")


def is_dodona_edu_dodona_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DODONA_EDU_DODONA_AVAILABLE


def dodona_edu_dodona_memory_add(text: str, namespace: str = "dodona_edu_dodona") -> str:
    """Store a note in the OKTIMAS memory layer under the dodona-edu/dodona namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dodona_edu_dodona_memory_search(query: str, namespace: str = "dodona_edu_dodona", k: int = 3) -> list:
    """Search OKTIMAS memory for dodona-edu/dodona notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dodona_edu_dodona_get_info() -> dict:
    """Return dodona-edu/dodona integration info for discovery/registry."""
    return {
        "name": "dodona-edu/dodona",
        "repo": "https://github.com/dodona-edu/dodona",
        "license": "unverified",
        "kind": "adapter",
        "available": _DODONA_EDU_DODONA_AVAILABLE,
        "load_error": _DODONA_EDU_DODONA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dodona_edu_dodona_available",
            "dodona_edu_dodona_memory_add",
            "dodona_edu_dodona_memory_search",
        ],
    }


__all__ = [
    "is_dodona_edu_dodona_available",
    "dodona_edu_dodona_memory_add",
    "dodona_edu_dodona_memory_search",
    "dodona_edu_dodona_get_info",
]

if _DODONA_EDU_DODONA_AVAILABLE:
    _logger.info("dodona-edu/dodona adapter configured")
else:
    _logger.debug("dodona-edu/dodona adapter not configured")
