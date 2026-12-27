"""planning-with-files integration for OKTIMAS.

planning-with-files (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/othmanadi/planning-with-files

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OTHMANADI_PLANNING_WITH_FILES_URL',)
_OTHMANADI_PLANNING_WITH_FILES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OTHMANADI_PLANNING_WITH_FILES_ENDPOINT = _val
        break
_OTHMANADI_PLANNING_WITH_FILES_AVAILABLE = bool(_OTHMANADI_PLANNING_WITH_FILES_ENDPOINT)
_OTHMANADI_PLANNING_WITH_FILES_IMPORT_ERROR = None if _OTHMANADI_PLANNING_WITH_FILES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the planning-with-files adapter"
)


_logger = logging.getLogger("oktimas.othmanadi_planning_with_files")


def is_othmanadi_planning_with_files_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OTHMANADI_PLANNING_WITH_FILES_AVAILABLE


def othmanadi_planning_with_files_memory_add(text: str, namespace: str = "othmanadi_planning_with_files") -> str:
    """Store a note in the OKTIMAS memory layer under the planning-with-files namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def othmanadi_planning_with_files_memory_search(query: str, namespace: str = "othmanadi_planning_with_files", k: int = 3) -> list:
    """Search OKTIMAS memory for planning-with-files notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def othmanadi_planning_with_files_get_info() -> dict:
    """Return planning-with-files integration info for discovery/registry."""
    return {
        "name": "planning-with-files",
        "repo": "https://github.com/othmanadi/planning-with-files",
        "license": "MIT",
        "kind": "adapter",
        "available": _OTHMANADI_PLANNING_WITH_FILES_AVAILABLE,
        "load_error": _OTHMANADI_PLANNING_WITH_FILES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_othmanadi_planning_with_files_available",
            "othmanadi_planning_with_files_memory_add",
            "othmanadi_planning_with_files_memory_search",
        ],
    }


__all__ = [
    "is_othmanadi_planning_with_files_available",
    "othmanadi_planning_with_files_memory_add",
    "othmanadi_planning_with_files_memory_search",
    "othmanadi_planning_with_files_get_info",
]

if _OTHMANADI_PLANNING_WITH_FILES_AVAILABLE:
    _logger.info("planning-with-files adapter configured")
else:
    _logger.debug("planning-with-files adapter not configured")
