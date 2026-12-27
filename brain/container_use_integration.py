"""container-use integration for OKTIMAS.

container-use (unverified) [378] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dagger/container-use

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONTAINER_USE_URL',)
_CONTAINER_USE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTAINER_USE_ENDPOINT = _val
        break
_CONTAINER_USE_AVAILABLE = bool(_CONTAINER_USE_ENDPOINT)
_CONTAINER_USE_IMPORT_ERROR = None if _CONTAINER_USE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the container-use adapter"
)


_logger = logging.getLogger("oktimas.container_use")


def is_container_use_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTAINER_USE_AVAILABLE


def container_use_memory_add(text: str, namespace: str = "container_use") -> str:
    """Store a note in the OKTIMAS memory layer under the container-use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def container_use_memory_search(query: str, namespace: str = "container_use", k: int = 3) -> list:
    """Search OKTIMAS memory for container-use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def container_use_get_info() -> dict:
    """Return container-use integration info for discovery/registry."""
    return {
        "name": "container-use",
        "repo": "https://github.com/dagger/container-use",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTAINER_USE_AVAILABLE,
        "load_error": _CONTAINER_USE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_container_use_available",
            "container_use_memory_add",
            "container_use_memory_search",
        ],
    }


__all__ = [
    "is_container_use_available",
    "container_use_memory_add",
    "container_use_memory_search",
    "container_use_get_info",
]

if _CONTAINER_USE_AVAILABLE:
    _logger.info("container-use adapter configured")
else:
    _logger.debug("container-use adapter not configured")
