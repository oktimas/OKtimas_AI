"""SORMAS-Foundation/SORMAS-Project integration for OKTIMAS.

SORMAS-Foundation/SORMAS-Project (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sormas-foundation/sormas-project

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SORMAS_FOUNDATION_SORMAS_PROJECT_URL',)
_SORMAS_FOUNDATION_SORMAS_PROJECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SORMAS_FOUNDATION_SORMAS_PROJECT_ENDPOINT = _val
        break
_SORMAS_FOUNDATION_SORMAS_PROJECT_AVAILABLE = bool(_SORMAS_FOUNDATION_SORMAS_PROJECT_ENDPOINT)
_SORMAS_FOUNDATION_SORMAS_PROJECT_IMPORT_ERROR = None if _SORMAS_FOUNDATION_SORMAS_PROJECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SORMAS-Foundation/SORMAS-Project adapter"
)


_logger = logging.getLogger("oktimas.sormas_foundation_sormas_project")


def is_sormas_foundation_sormas_project_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SORMAS_FOUNDATION_SORMAS_PROJECT_AVAILABLE


def sormas_foundation_sormas_project_memory_add(text: str, namespace: str = "sormas_foundation_sormas_project") -> str:
    """Store a note in the OKTIMAS memory layer under the SORMAS-Foundation/SORMAS-Project namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sormas_foundation_sormas_project_memory_search(query: str, namespace: str = "sormas_foundation_sormas_project", k: int = 3) -> list:
    """Search OKTIMAS memory for SORMAS-Foundation/SORMAS-Project notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sormas_foundation_sormas_project_get_info() -> dict:
    """Return SORMAS-Foundation/SORMAS-Project integration info for discovery/registry."""
    return {
        "name": "SORMAS-Foundation/SORMAS-Project",
        "repo": "https://github.com/sormas-foundation/sormas-project",
        "license": "unverified",
        "kind": "adapter",
        "available": _SORMAS_FOUNDATION_SORMAS_PROJECT_AVAILABLE,
        "load_error": _SORMAS_FOUNDATION_SORMAS_PROJECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sormas_foundation_sormas_project_available",
            "sormas_foundation_sormas_project_memory_add",
            "sormas_foundation_sormas_project_memory_search",
        ],
    }


__all__ = [
    "is_sormas_foundation_sormas_project_available",
    "sormas_foundation_sormas_project_memory_add",
    "sormas_foundation_sormas_project_memory_search",
    "sormas_foundation_sormas_project_get_info",
]

if _SORMAS_FOUNDATION_SORMAS_PROJECT_AVAILABLE:
    _logger.info("SORMAS-Foundation/SORMAS-Project adapter configured")
else:
    _logger.debug("SORMAS-Foundation/SORMAS-Project adapter not configured")
