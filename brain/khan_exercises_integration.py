"""Khan integration for OKTIMAS.

Khan (unverified) [1403] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Khan/khan-exercises

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KHAN_EXERCISES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KHAN_EXERCISES_ENDPOINT = _val
        break
_KHAN_EXERCISES_AVAILABLE = bool(_KHAN_EXERCISES_ENDPOINT)
_KHAN_EXERCISES_IMPORT_ERROR = None if _KHAN_EXERCISES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Khan adapter"
)


_logger = logging.getLogger("oktimas.khan_exercises")


def is_khan_exercises_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KHAN_EXERCISES_AVAILABLE


def khan_exercises_memory_add(text: str, namespace: str = "khan_exercises") -> str:
    """Store a note in the OKTIMAS memory layer under the Khan namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def khan_exercises_memory_search(query: str, namespace: str = "khan_exercises", k: int = 3) -> list:
    """Search OKTIMAS memory for Khan notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def khan_exercises_get_info() -> dict:
    """Return Khan integration info for discovery/registry."""
    return {
        "name": "Khan",
        "repo": "https://github.com/Khan/khan-exercises",
        "license": "unverified",
        "kind": "adapter",
        "available": _KHAN_EXERCISES_AVAILABLE,
        "load_error": _KHAN_EXERCISES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_khan_exercises_available",
            "khan_exercises_memory_add",
            "khan_exercises_memory_search",
        ],
    }


__all__ = [
    "is_khan_exercises_available",
    "khan_exercises_memory_add",
    "khan_exercises_memory_search",
    "khan_exercises_get_info",
]

if _KHAN_EXERCISES_AVAILABLE:
    _logger.info("Khan adapter configured")
else:
    _logger.debug("Khan adapter not configured")
