"""JAX integration for OKTIMAS.

JAX (Apache-2.0) [B173] — optional Python package bridge with OKTIMAS memory.
https://github.com/jax-ml/jax

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JAX_AVAILABLE = False
_JAX_IMPORT_ERROR = None
try:
    import jax  # type: ignore
    _JAX_AVAILABLE = True
    _JAX_IMPORT_ERROR = None
except Exception as exc:
    _JAX_AVAILABLE = False
    _JAX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jax")
_ENV_REQUIRED = ()


def is_jax_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JAX_AVAILABLE


def jax_memory_add(text: str, namespace: str = "jax") -> str:
    """Store a note in the OKTIMAS memory layer under the JAX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jax_memory_search(query: str, namespace: str = "jax", k: int = 3) -> list:
    """Search OKTIMAS memory for JAX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jax_get_info() -> dict:
    """Return JAX integration info for discovery/registry."""
    info = {
        "name": "JAX",
        "repo": "https://github.com/jax-ml/jax",
        "license": "Apache-2.0",
        "package": "jax",
        "available": _JAX_AVAILABLE,
        "load_error": _JAX_IMPORT_ERROR,
        "capabilities": [
            "is_jax_available",
            "jax_memory_add",
            "jax_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jax_available",
    "jax_memory_add",
    "jax_memory_search",
    "jax_get_info",
]

if _JAX_AVAILABLE:
    _logger.info("JAX integration loaded")
else:
    _logger.debug("JAX not available - no-op bridge")
