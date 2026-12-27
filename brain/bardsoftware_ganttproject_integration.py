"""bardsoftware/ganttproject integration for OKTIMAS.

bardsoftware/ganttproject (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bardsoftware/ganttproject

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BARDSOFTWARE_GANTTPROJECT_URL',)
_BARDSOFTWARE_GANTTPROJECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BARDSOFTWARE_GANTTPROJECT_ENDPOINT = _val
        break
_BARDSOFTWARE_GANTTPROJECT_AVAILABLE = bool(_BARDSOFTWARE_GANTTPROJECT_ENDPOINT)
_BARDSOFTWARE_GANTTPROJECT_IMPORT_ERROR = None if _BARDSOFTWARE_GANTTPROJECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bardsoftware/ganttproject adapter"
)


_logger = logging.getLogger("oktimas.bardsoftware_ganttproject")


def is_bardsoftware_ganttproject_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BARDSOFTWARE_GANTTPROJECT_AVAILABLE


def bardsoftware_ganttproject_memory_add(text: str, namespace: str = "bardsoftware_ganttproject") -> str:
    """Store a note in the OKTIMAS memory layer under the bardsoftware/ganttproject namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bardsoftware_ganttproject_memory_search(query: str, namespace: str = "bardsoftware_ganttproject", k: int = 3) -> list:
    """Search OKTIMAS memory for bardsoftware/ganttproject notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bardsoftware_ganttproject_get_info() -> dict:
    """Return bardsoftware/ganttproject integration info for discovery/registry."""
    return {
        "name": "bardsoftware/ganttproject",
        "repo": "https://github.com/bardsoftware/ganttproject",
        "license": "unverified",
        "kind": "adapter",
        "available": _BARDSOFTWARE_GANTTPROJECT_AVAILABLE,
        "load_error": _BARDSOFTWARE_GANTTPROJECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bardsoftware_ganttproject_available",
            "bardsoftware_ganttproject_memory_add",
            "bardsoftware_ganttproject_memory_search",
        ],
    }


__all__ = [
    "is_bardsoftware_ganttproject_available",
    "bardsoftware_ganttproject_memory_add",
    "bardsoftware_ganttproject_memory_search",
    "bardsoftware_ganttproject_get_info",
]

if _BARDSOFTWARE_GANTTPROJECT_AVAILABLE:
    _logger.info("bardsoftware/ganttproject adapter configured")
else:
    _logger.debug("bardsoftware/ganttproject adapter not configured")
