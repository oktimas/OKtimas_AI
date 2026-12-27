"""ProjectMem integration for OKTIMAS.

ProjectMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/riponcm/projectmem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PROJECTMEM_URL',)
_PROJECTMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PROJECTMEM_ENDPOINT = _val
        break
_PROJECTMEM_AVAILABLE = bool(_PROJECTMEM_ENDPOINT)
_PROJECTMEM_IMPORT_ERROR = None if _PROJECTMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ProjectMem adapter"
)


_logger = logging.getLogger("oktimas.projectmem")


def is_projectmem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PROJECTMEM_AVAILABLE


def projectmem_memory_add(text: str, namespace: str = "projectmem") -> str:
    """Store a note in the OKTIMAS memory layer under the ProjectMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def projectmem_memory_search(query: str, namespace: str = "projectmem", k: int = 3) -> list:
    """Search OKTIMAS memory for ProjectMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def projectmem_get_info() -> dict:
    """Return ProjectMem integration info for discovery/registry."""
    return {
        "name": "ProjectMem",
        "repo": "https://github.com/riponcm/projectmem",
        "license": "unverified",
        "kind": "adapter",
        "available": _PROJECTMEM_AVAILABLE,
        "load_error": _PROJECTMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_projectmem_available",
            "projectmem_memory_add",
            "projectmem_memory_search",
        ],
    }


__all__ = [
    "is_projectmem_available",
    "projectmem_memory_add",
    "projectmem_memory_search",
    "projectmem_get_info",
]

if _PROJECTMEM_AVAILABLE:
    _logger.info("ProjectMem adapter configured")
else:
    _logger.debug("ProjectMem adapter not configured")
