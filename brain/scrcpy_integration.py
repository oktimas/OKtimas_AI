"""scrcpy integration for OKTIMAS.

scrcpy (unverified) [51] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Genymobile/scrcpy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SCRCPY_URL',)
_SCRCPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SCRCPY_ENDPOINT = _val
        break
_SCRCPY_AVAILABLE = bool(_SCRCPY_ENDPOINT)
_SCRCPY_IMPORT_ERROR = None if _SCRCPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the scrcpy adapter"
)


_logger = logging.getLogger("oktimas.scrcpy")


def is_scrcpy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SCRCPY_AVAILABLE


def scrcpy_memory_add(text: str, namespace: str = "scrcpy") -> str:
    """Store a note in the OKTIMAS memory layer under the scrcpy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scrcpy_memory_search(query: str, namespace: str = "scrcpy", k: int = 3) -> list:
    """Search OKTIMAS memory for scrcpy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scrcpy_get_info() -> dict:
    """Return scrcpy integration info for discovery/registry."""
    return {
        "name": "scrcpy",
        "repo": "https://github.com/Genymobile/scrcpy",
        "license": "unverified",
        "kind": "adapter",
        "available": _SCRCPY_AVAILABLE,
        "load_error": _SCRCPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_scrcpy_available",
            "scrcpy_memory_add",
            "scrcpy_memory_search",
        ],
    }


__all__ = [
    "is_scrcpy_available",
    "scrcpy_memory_add",
    "scrcpy_memory_search",
    "scrcpy_get_info",
]

if _SCRCPY_AVAILABLE:
    _logger.info("scrcpy adapter configured")
else:
    _logger.debug("scrcpy adapter not configured")
