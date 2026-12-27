"""Project Aria Tools integration for OKTIMAS.

Project Aria Tools (unverified) [550] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/facebookresearch/projectaria_tools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROJECT_ARIA_TOOLS_URL',)
_PROJECT_ARIA_TOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJECT_ARIA_TOOLS_ENDPOINT = _val
        break
_PROJECT_ARIA_TOOLS_AVAILABLE = bool(_PROJECT_ARIA_TOOLS_ENDPOINT)
_PROJECT_ARIA_TOOLS_IMPORT_ERROR = None if _PROJECT_ARIA_TOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Project Aria Tools adapter"
)


_logger = logging.getLogger("oktimas.project_aria_tools")


def is_project_aria_tools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJECT_ARIA_TOOLS_AVAILABLE


def project_aria_tools_memory_add(text: str, namespace: str = "project_aria_tools") -> str:
    """Store a note in the OKTIMAS memory layer under the Project Aria Tools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def project_aria_tools_memory_search(query: str, namespace: str = "project_aria_tools", k: int = 3) -> list:
    """Search OKTIMAS memory for Project Aria Tools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def project_aria_tools_get_info() -> dict:
    """Return Project Aria Tools integration info for discovery/registry."""
    return {
        "name": "Project Aria Tools",
        "repo": "https://github.com/facebookresearch/projectaria_tools",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJECT_ARIA_TOOLS_AVAILABLE,
        "load_error": _PROJECT_ARIA_TOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_project_aria_tools_available",
            "project_aria_tools_memory_add",
            "project_aria_tools_memory_search",
        ],
    }


__all__ = [
    "is_project_aria_tools_available",
    "project_aria_tools_memory_add",
    "project_aria_tools_memory_search",
    "project_aria_tools_get_info",
]

if _PROJECT_ARIA_TOOLS_AVAILABLE:
    _logger.info("Project Aria Tools adapter configured")
else:
    _logger.debug("Project Aria Tools adapter not configured")
