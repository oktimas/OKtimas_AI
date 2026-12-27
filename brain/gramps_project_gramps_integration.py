"""gramps-project/gramps integration for OKTIMAS.

gramps-project/gramps (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gramps-project/gramps

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRAMPS_PROJECT_GRAMPS_URL',)
_GRAMPS_PROJECT_GRAMPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRAMPS_PROJECT_GRAMPS_ENDPOINT = _val
        break
_GRAMPS_PROJECT_GRAMPS_AVAILABLE = bool(_GRAMPS_PROJECT_GRAMPS_ENDPOINT)
_GRAMPS_PROJECT_GRAMPS_IMPORT_ERROR = None if _GRAMPS_PROJECT_GRAMPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gramps-project/gramps adapter"
)


_logger = logging.getLogger("oktimas.gramps_project_gramps")


def is_gramps_project_gramps_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRAMPS_PROJECT_GRAMPS_AVAILABLE


def gramps_project_gramps_memory_add(text: str, namespace: str = "gramps_project_gramps") -> str:
    """Store a note in the OKTIMAS memory layer under the gramps-project/gramps namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gramps_project_gramps_memory_search(query: str, namespace: str = "gramps_project_gramps", k: int = 3) -> list:
    """Search OKTIMAS memory for gramps-project/gramps notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gramps_project_gramps_get_info() -> dict:
    """Return gramps-project/gramps integration info for discovery/registry."""
    return {
        "name": "gramps-project/gramps",
        "repo": "https://github.com/gramps-project/gramps",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRAMPS_PROJECT_GRAMPS_AVAILABLE,
        "load_error": _GRAMPS_PROJECT_GRAMPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gramps_project_gramps_available",
            "gramps_project_gramps_memory_add",
            "gramps_project_gramps_memory_search",
        ],
    }


__all__ = [
    "is_gramps_project_gramps_available",
    "gramps_project_gramps_memory_add",
    "gramps_project_gramps_memory_search",
    "gramps_project_gramps_get_info",
]

if _GRAMPS_PROJECT_GRAMPS_AVAILABLE:
    _logger.info("gramps-project/gramps adapter configured")
else:
    _logger.debug("gramps-project/gramps adapter not configured")
