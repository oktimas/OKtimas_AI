"""developer-roadmap integration for OKTIMAS.

developer-roadmap (unverified) [1324] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nilbuild/developer-roadmap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DEVELOPER_ROADMAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEVELOPER_ROADMAP_ENDPOINT = _val
        break
_DEVELOPER_ROADMAP_AVAILABLE = bool(_DEVELOPER_ROADMAP_ENDPOINT)
_DEVELOPER_ROADMAP_IMPORT_ERROR = None if _DEVELOPER_ROADMAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the developer-roadmap adapter"
)


_logger = logging.getLogger("oktimas.developer_roadmap")


def is_developer_roadmap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEVELOPER_ROADMAP_AVAILABLE


def developer_roadmap_memory_add(text: str, namespace: str = "developer_roadmap") -> str:
    """Store a note in the OKTIMAS memory layer under the developer-roadmap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def developer_roadmap_memory_search(query: str, namespace: str = "developer_roadmap", k: int = 3) -> list:
    """Search OKTIMAS memory for developer-roadmap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def developer_roadmap_get_info() -> dict:
    """Return developer-roadmap integration info for discovery/registry."""
    return {
        "name": "developer-roadmap",
        "repo": "https://github.com/nilbuild/developer-roadmap",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEVELOPER_ROADMAP_AVAILABLE,
        "load_error": _DEVELOPER_ROADMAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_developer_roadmap_available",
            "developer_roadmap_memory_add",
            "developer_roadmap_memory_search",
        ],
    }


__all__ = [
    "is_developer_roadmap_available",
    "developer_roadmap_memory_add",
    "developer_roadmap_memory_search",
    "developer_roadmap_get_info",
]

if _DEVELOPER_ROADMAP_AVAILABLE:
    _logger.info("developer-roadmap adapter configured")
else:
    _logger.debug("developer-roadmap adapter not configured")
