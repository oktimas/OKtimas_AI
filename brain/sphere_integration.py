"""sphere integration for OKTIMAS.

sphere (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unicity-sphere/sphere

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPHERE_URL',)
_SPHERE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPHERE_ENDPOINT = _val
        break
_SPHERE_AVAILABLE = bool(_SPHERE_ENDPOINT)
_SPHERE_IMPORT_ERROR = None if _SPHERE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sphere adapter"
)


_logger = logging.getLogger("oktimas.sphere")


def is_sphere_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPHERE_AVAILABLE


def sphere_memory_add(text: str, namespace: str = "sphere") -> str:
    """Store a note in the OKTIMAS memory layer under the sphere namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sphere_memory_search(query: str, namespace: str = "sphere", k: int = 3) -> list:
    """Search OKTIMAS memory for sphere notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sphere_get_info() -> dict:
    """Return sphere integration info for discovery/registry."""
    return {
        "name": "sphere",
        "repo": "https://github.com/unicity-sphere/sphere",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPHERE_AVAILABLE,
        "load_error": _SPHERE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sphere_available",
            "sphere_memory_add",
            "sphere_memory_search",
        ],
    }


__all__ = [
    "is_sphere_available",
    "sphere_memory_add",
    "sphere_memory_search",
    "sphere_get_info",
]

if _SPHERE_AVAILABLE:
    _logger.info("sphere adapter configured")
else:
    _logger.debug("sphere adapter not configured")
