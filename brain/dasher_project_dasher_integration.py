"""dasher-project/dasher integration for OKTIMAS.

dasher-project/dasher (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dasher-project/dasher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DASHER_PROJECT_DASHER_URL',)
_DASHER_PROJECT_DASHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DASHER_PROJECT_DASHER_ENDPOINT = _val
        break
_DASHER_PROJECT_DASHER_AVAILABLE = bool(_DASHER_PROJECT_DASHER_ENDPOINT)
_DASHER_PROJECT_DASHER_IMPORT_ERROR = None if _DASHER_PROJECT_DASHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dasher-project/dasher adapter"
)


_logger = logging.getLogger("oktimas.dasher_project_dasher")


def is_dasher_project_dasher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DASHER_PROJECT_DASHER_AVAILABLE


def dasher_project_dasher_memory_add(text: str, namespace: str = "dasher_project_dasher") -> str:
    """Store a note in the OKTIMAS memory layer under the dasher-project/dasher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dasher_project_dasher_memory_search(query: str, namespace: str = "dasher_project_dasher", k: int = 3) -> list:
    """Search OKTIMAS memory for dasher-project/dasher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dasher_project_dasher_get_info() -> dict:
    """Return dasher-project/dasher integration info for discovery/registry."""
    return {
        "name": "dasher-project/dasher",
        "repo": "https://github.com/dasher-project/dasher",
        "license": "unverified",
        "kind": "adapter",
        "available": _DASHER_PROJECT_DASHER_AVAILABLE,
        "load_error": _DASHER_PROJECT_DASHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dasher_project_dasher_available",
            "dasher_project_dasher_memory_add",
            "dasher_project_dasher_memory_search",
        ],
    }


__all__ = [
    "is_dasher_project_dasher_available",
    "dasher_project_dasher_memory_add",
    "dasher_project_dasher_memory_search",
    "dasher_project_dasher_get_info",
]

if _DASHER_PROJECT_DASHER_AVAILABLE:
    _logger.info("dasher-project/dasher adapter configured")
else:
    _logger.debug("dasher-project/dasher adapter not configured")
