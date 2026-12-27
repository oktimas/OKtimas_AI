"""toggl-open-source/toggldesktop integration for OKTIMAS.

toggl-open-source/toggldesktop (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/toggl-open-source/toggldesktop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TOGGL_OPEN_SOURCE_TOGGLDESKTOP_URL',)
_TOGGL_OPEN_SOURCE_TOGGLDESKTOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_ENDPOINT = _val
        break
_TOGGL_OPEN_SOURCE_TOGGLDESKTOP_AVAILABLE = bool(_TOGGL_OPEN_SOURCE_TOGGLDESKTOP_ENDPOINT)
_TOGGL_OPEN_SOURCE_TOGGLDESKTOP_IMPORT_ERROR = None if _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the toggl-open-source/toggldesktop adapter"
)


_logger = logging.getLogger("oktimas.toggl_open_source_toggldesktop")


def is_toggl_open_source_toggldesktop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_AVAILABLE


def toggl_open_source_toggldesktop_memory_add(text: str, namespace: str = "toggl_open_source_toggldesktop") -> str:
    """Store a note in the OKTIMAS memory layer under the toggl-open-source/toggldesktop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def toggl_open_source_toggldesktop_memory_search(query: str, namespace: str = "toggl_open_source_toggldesktop", k: int = 3) -> list:
    """Search OKTIMAS memory for toggl-open-source/toggldesktop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def toggl_open_source_toggldesktop_get_info() -> dict:
    """Return toggl-open-source/toggldesktop integration info for discovery/registry."""
    return {
        "name": "toggl-open-source/toggldesktop",
        "repo": "https://github.com/toggl-open-source/toggldesktop",
        "license": "unverified",
        "kind": "adapter",
        "available": _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_AVAILABLE,
        "load_error": _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_toggl_open_source_toggldesktop_available",
            "toggl_open_source_toggldesktop_memory_add",
            "toggl_open_source_toggldesktop_memory_search",
        ],
    }


__all__ = [
    "is_toggl_open_source_toggldesktop_available",
    "toggl_open_source_toggldesktop_memory_add",
    "toggl_open_source_toggldesktop_memory_search",
    "toggl_open_source_toggldesktop_get_info",
]

if _TOGGL_OPEN_SOURCE_TOGGLDESKTOP_AVAILABLE:
    _logger.info("toggl-open-source/toggldesktop adapter configured")
else:
    _logger.debug("toggl-open-source/toggldesktop adapter not configured")
