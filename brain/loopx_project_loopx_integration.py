"""loopx integration for OKTIMAS.

loopx (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/loopx-project/loopx

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOOPX_PROJECT_LOOPX_URL',)
_LOOPX_PROJECT_LOOPX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOOPX_PROJECT_LOOPX_ENDPOINT = _val
        break
_LOOPX_PROJECT_LOOPX_AVAILABLE = bool(_LOOPX_PROJECT_LOOPX_ENDPOINT)
_LOOPX_PROJECT_LOOPX_IMPORT_ERROR = None if _LOOPX_PROJECT_LOOPX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the loopx adapter"
)


_logger = logging.getLogger("oktimas.loopx_project_loopx")


def is_loopx_project_loopx_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOOPX_PROJECT_LOOPX_AVAILABLE


def loopx_project_loopx_memory_add(text: str, namespace: str = "loopx_project_loopx") -> str:
    """Store a note in the OKTIMAS memory layer under the loopx namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def loopx_project_loopx_memory_search(query: str, namespace: str = "loopx_project_loopx", k: int = 3) -> list:
    """Search OKTIMAS memory for loopx notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def loopx_project_loopx_get_info() -> dict:
    """Return loopx integration info for discovery/registry."""
    return {
        "name": "loopx",
        "repo": "https://github.com/loopx-project/loopx",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LOOPX_PROJECT_LOOPX_AVAILABLE,
        "load_error": _LOOPX_PROJECT_LOOPX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_loopx_project_loopx_available",
            "loopx_project_loopx_memory_add",
            "loopx_project_loopx_memory_search",
        ],
    }


__all__ = [
    "is_loopx_project_loopx_available",
    "loopx_project_loopx_memory_add",
    "loopx_project_loopx_memory_search",
    "loopx_project_loopx_get_info",
]

if _LOOPX_PROJECT_LOOPX_AVAILABLE:
    _logger.info("loopx adapter configured")
else:
    _logger.debug("loopx adapter not configured")
