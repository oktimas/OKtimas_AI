"""Bullet integration for OKTIMAS.

Physics simulation via pybullet.
https://github.com/bulletphysics/bullet3

License: Zlib. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BULLET_AVAILABLE = False
_BULLET_IMPORT_ERROR = None
try:
    import pybullet  # type: ignore
    _BULLET_AVAILABLE = True
    _BULLET_IMPORT_ERROR = None
except Exception as exc:
    _BULLET_AVAILABLE = False
    _BULLET_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bullet")
_ENV_REQUIRED = ()


def is_bullet_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BULLET_AVAILABLE


def bullet_memory_add(text: str, namespace: str = "bullet") -> str:
    """Store a note in the OKTIMAS memory layer under the Bullet namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bullet_memory_search(query: str, namespace: str = "bullet", k: int = 3) -> list:
    """Search OKTIMAS memory for Bullet notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bullet_get_info() -> dict:
    """Return Bullet integration info for discovery/registry."""
    info = {
        "name": "Bullet",
        "repo": "https://github.com/bulletphysics/bullet3",
        "license": "Zlib",
        "package": "pybullet",
        "available": _BULLET_AVAILABLE,
        "load_error": _BULLET_IMPORT_ERROR,
        "capabilities": [
            "is_bullet_available",
            "bullet_memory_add",
            "bullet_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bullet_available",
    "bullet_memory_add",
    "bullet_memory_search",
    "bullet_get_info",
]

if _BULLET_AVAILABLE:
    _logger.info("Bullet integration loaded")
else:
    _logger.debug("Bullet not available - no-op bridge")
