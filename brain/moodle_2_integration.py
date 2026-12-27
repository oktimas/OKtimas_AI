"""moodle integration for OKTIMAS.

moodle (unverified) [1350] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/moodle/moodle

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MOODLE_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOODLE_2_ENDPOINT = _val
        break
_MOODLE_2_AVAILABLE = bool(_MOODLE_2_ENDPOINT)
_MOODLE_2_IMPORT_ERROR = None if _MOODLE_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the moodle adapter"
)


_logger = logging.getLogger("oktimas.moodle_2")


def is_moodle_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOODLE_2_AVAILABLE


def moodle_2_memory_add(text: str, namespace: str = "moodle_2") -> str:
    """Store a note in the OKTIMAS memory layer under the moodle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moodle_2_memory_search(query: str, namespace: str = "moodle_2", k: int = 3) -> list:
    """Search OKTIMAS memory for moodle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moodle_2_get_info() -> dict:
    """Return moodle integration info for discovery/registry."""
    return {
        "name": "moodle",
        "repo": "https://github.com/moodle/moodle",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOODLE_2_AVAILABLE,
        "load_error": _MOODLE_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moodle_2_available",
            "moodle_2_memory_add",
            "moodle_2_memory_search",
        ],
    }


__all__ = [
    "is_moodle_2_available",
    "moodle_2_memory_add",
    "moodle_2_memory_search",
    "moodle_2_get_info",
]

if _MOODLE_2_AVAILABLE:
    _logger.info("moodle adapter configured")
else:
    _logger.debug("moodle adapter not configured")
