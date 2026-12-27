"""Ray integration for OKTIMAS.

Ray (Apache-2.0) [335] — optional Python package bridge with OKTIMAS memory.
https://github.com/ray-project/ray

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RAY_AVAILABLE = False
_RAY_IMPORT_ERROR = None
try:
    import ray  # type: ignore
    _RAY_AVAILABLE = True
    _RAY_IMPORT_ERROR = None
except Exception as exc:
    _RAY_AVAILABLE = False
    _RAY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ray")
_ENV_REQUIRED = ()


def is_ray_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RAY_AVAILABLE


def ray_memory_add(text: str, namespace: str = "ray") -> str:
    """Store a note in the OKTIMAS memory layer under the Ray namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ray_memory_search(query: str, namespace: str = "ray", k: int = 3) -> list:
    """Search OKTIMAS memory for Ray notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ray_get_info() -> dict:
    """Return Ray integration info for discovery/registry."""
    info = {
        "name": "Ray",
        "repo": "https://github.com/ray-project/ray",
        "license": "Apache-2.0",
        "package": "ray",
        "available": _RAY_AVAILABLE,
        "load_error": _RAY_IMPORT_ERROR,
        "capabilities": [
            "is_ray_available",
            "ray_memory_add",
            "ray_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ray_available",
    "ray_memory_add",
    "ray_memory_search",
    "ray_get_info",
]

if _RAY_AVAILABLE:
    _logger.info("Ray integration loaded")
else:
    _logger.debug("Ray not available - no-op bridge")
