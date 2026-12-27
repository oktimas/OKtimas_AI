"""project-based-learning integration for OKTIMAS.

project-based-learning (unverified) [1327] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/practical-tutorials/project-based-learning

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PROJECT_BASED_LEARNING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJECT_BASED_LEARNING_ENDPOINT = _val
        break
_PROJECT_BASED_LEARNING_AVAILABLE = bool(_PROJECT_BASED_LEARNING_ENDPOINT)
_PROJECT_BASED_LEARNING_IMPORT_ERROR = None if _PROJECT_BASED_LEARNING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the project-based-learning adapter"
)


_logger = logging.getLogger("oktimas.project_based_learning")


def is_project_based_learning_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJECT_BASED_LEARNING_AVAILABLE


def project_based_learning_memory_add(text: str, namespace: str = "project_based_learning") -> str:
    """Store a note in the OKTIMAS memory layer under the project-based-learning namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def project_based_learning_memory_search(query: str, namespace: str = "project_based_learning", k: int = 3) -> list:
    """Search OKTIMAS memory for project-based-learning notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def project_based_learning_get_info() -> dict:
    """Return project-based-learning integration info for discovery/registry."""
    return {
        "name": "project-based-learning",
        "repo": "https://github.com/practical-tutorials/project-based-learning",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJECT_BASED_LEARNING_AVAILABLE,
        "load_error": _PROJECT_BASED_LEARNING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_project_based_learning_available",
            "project_based_learning_memory_add",
            "project_based_learning_memory_search",
        ],
    }


__all__ = [
    "is_project_based_learning_available",
    "project_based_learning_memory_add",
    "project_based_learning_memory_search",
    "project_based_learning_get_info",
]

if _PROJECT_BASED_LEARNING_AVAILABLE:
    _logger.info("project-based-learning adapter configured")
else:
    _logger.debug("project-based-learning adapter not configured")
