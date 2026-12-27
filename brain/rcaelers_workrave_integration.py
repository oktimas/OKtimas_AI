"""rcaelers/workrave integration for OKTIMAS.

rcaelers/workrave (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rcaelers/workrave

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RCAELERS_WORKRAVE_URL',)
_RCAELERS_WORKRAVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RCAELERS_WORKRAVE_ENDPOINT = _val
        break
_RCAELERS_WORKRAVE_AVAILABLE = bool(_RCAELERS_WORKRAVE_ENDPOINT)
_RCAELERS_WORKRAVE_IMPORT_ERROR = None if _RCAELERS_WORKRAVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rcaelers/workrave adapter"
)


_logger = logging.getLogger("oktimas.rcaelers_workrave")


def is_rcaelers_workrave_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RCAELERS_WORKRAVE_AVAILABLE


def rcaelers_workrave_memory_add(text: str, namespace: str = "rcaelers_workrave") -> str:
    """Store a note in the OKTIMAS memory layer under the rcaelers/workrave namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rcaelers_workrave_memory_search(query: str, namespace: str = "rcaelers_workrave", k: int = 3) -> list:
    """Search OKTIMAS memory for rcaelers/workrave notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rcaelers_workrave_get_info() -> dict:
    """Return rcaelers/workrave integration info for discovery/registry."""
    return {
        "name": "rcaelers/workrave",
        "repo": "https://github.com/rcaelers/workrave",
        "license": "unverified",
        "kind": "adapter",
        "available": _RCAELERS_WORKRAVE_AVAILABLE,
        "load_error": _RCAELERS_WORKRAVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rcaelers_workrave_available",
            "rcaelers_workrave_memory_add",
            "rcaelers_workrave_memory_search",
        ],
    }


__all__ = [
    "is_rcaelers_workrave_available",
    "rcaelers_workrave_memory_add",
    "rcaelers_workrave_memory_search",
    "rcaelers_workrave_get_info",
]

if _RCAELERS_WORKRAVE_AVAILABLE:
    _logger.info("rcaelers/workrave adapter configured")
else:
    _logger.debug("rcaelers/workrave adapter not configured")
