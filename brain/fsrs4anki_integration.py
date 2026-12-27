"""fsrs4anki integration for OKTIMAS.

fsrs4anki (unverified) [1356] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-spaced-repetition/fsrs4anki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FSRS4ANKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FSRS4ANKI_ENDPOINT = _val
        break
_FSRS4ANKI_AVAILABLE = bool(_FSRS4ANKI_ENDPOINT)
_FSRS4ANKI_IMPORT_ERROR = None if _FSRS4ANKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fsrs4anki adapter"
)


_logger = logging.getLogger("oktimas.fsrs4anki")


def is_fsrs4anki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FSRS4ANKI_AVAILABLE


def fsrs4anki_memory_add(text: str, namespace: str = "fsrs4anki") -> str:
    """Store a note in the OKTIMAS memory layer under the fsrs4anki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fsrs4anki_memory_search(query: str, namespace: str = "fsrs4anki", k: int = 3) -> list:
    """Search OKTIMAS memory for fsrs4anki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fsrs4anki_get_info() -> dict:
    """Return fsrs4anki integration info for discovery/registry."""
    return {
        "name": "fsrs4anki",
        "repo": "https://github.com/open-spaced-repetition/fsrs4anki",
        "license": "unverified",
        "kind": "adapter",
        "available": _FSRS4ANKI_AVAILABLE,
        "load_error": _FSRS4ANKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fsrs4anki_available",
            "fsrs4anki_memory_add",
            "fsrs4anki_memory_search",
        ],
    }


__all__ = [
    "is_fsrs4anki_available",
    "fsrs4anki_memory_add",
    "fsrs4anki_memory_search",
    "fsrs4anki_get_info",
]

if _FSRS4ANKI_AVAILABLE:
    _logger.info("fsrs4anki adapter configured")
else:
    _logger.debug("fsrs4anki adapter not configured")
