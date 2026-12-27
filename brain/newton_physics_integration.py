"""Newton Physics integration for OKTIMAS.

Newton Physics (unverified) [359] — optional Python package bridge with OKTIMAS memory.
https://github.com/newton-physics/newton

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEWTON_PHYSICS_AVAILABLE = False
_NEWTON_PHYSICS_IMPORT_ERROR = None
try:
    import newton_physics  # type: ignore
    _NEWTON_PHYSICS_AVAILABLE = True
    _NEWTON_PHYSICS_IMPORT_ERROR = None
except BaseException as exc:
    _NEWTON_PHYSICS_AVAILABLE = False
    _NEWTON_PHYSICS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.newton_physics")
_ENV_REQUIRED = ('NEWTON_PHYSICS_URL',)


def is_newton_physics_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEWTON_PHYSICS_AVAILABLE


def newton_physics_memory_add(text: str, namespace: str = "newton_physics") -> str:
    """Store a note in the OKTIMAS memory layer under the Newton Physics namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def newton_physics_memory_search(query: str, namespace: str = "newton_physics", k: int = 3) -> list:
    """Search OKTIMAS memory for Newton Physics notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def newton_physics_get_info() -> dict:
    """Return Newton Physics integration info for discovery/registry."""
    info = {
        "name": "Newton Physics",
        "repo": "https://github.com/newton-physics/newton",
        "license": "unverified",
        "package": "newton-physics",
        "available": _NEWTON_PHYSICS_AVAILABLE,
        "load_error": _NEWTON_PHYSICS_IMPORT_ERROR,
        "capabilities": [
            "is_newton_physics_available",
            "newton_physics_memory_add",
            "newton_physics_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_newton_physics_available",
    "newton_physics_memory_add",
    "newton_physics_memory_search",
    "newton_physics_get_info",
]

if _NEWTON_PHYSICS_AVAILABLE:
    _logger.info("Newton Physics integration loaded")
else:
    _logger.debug("Newton Physics not available - no-op bridge")
