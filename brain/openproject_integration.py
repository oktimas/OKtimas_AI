"""OpenProject integration for OKTIMAS.

Project management API.
https://github.com/opf/openproject

License: GPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENPROJECT_BASE_URL',)
_OPENPROJECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENPROJECT_ENDPOINT = _val
        break
_OPENPROJECT_AVAILABLE = bool(_OPENPROJECT_ENDPOINT)
_OPENPROJECT_IMPORT_ERROR = None if _OPENPROJECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenProject adapter"
)


_logger = logging.getLogger("oktimas.openproject")


def is_openproject_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENPROJECT_AVAILABLE


def openproject_memory_add(text: str, namespace: str = "openproject") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenProject namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openproject_memory_search(query: str, namespace: str = "openproject", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenProject notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openproject_get_info() -> dict:
    """Return OpenProject integration info for discovery/registry."""
    return {
        "name": "OpenProject",
        "repo": "https://github.com/opf/openproject",
        "license": "GPL-3.0",
        "kind": "adapter",
        "available": _OPENPROJECT_AVAILABLE,
        "load_error": _OPENPROJECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openproject_available",
            "openproject_memory_add",
            "openproject_memory_search",
        ],
    }


__all__ = [
    "is_openproject_available",
    "openproject_memory_add",
    "openproject_memory_search",
    "openproject_get_info",
]

if _OPENPROJECT_AVAILABLE:
    _logger.info("OpenProject adapter configured")
else:
    _logger.debug("OpenProject adapter not configured")
