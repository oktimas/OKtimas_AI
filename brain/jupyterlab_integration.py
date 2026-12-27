"""JupyterLab integration for OKTIMAS.

JupyterLab (BSD-3-Clause) [B314] — optional Python package bridge with OKTIMAS memory.
https://github.com/jupyterlab/jupyterlab

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JUPYTERLAB_AVAILABLE = False
_JUPYTERLAB_IMPORT_ERROR = None
try:
    import jupyterlab  # type: ignore
    _JUPYTERLAB_AVAILABLE = True
    _JUPYTERLAB_IMPORT_ERROR = None
except Exception as exc:
    _JUPYTERLAB_AVAILABLE = False
    _JUPYTERLAB_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jupyterlab")
_ENV_REQUIRED = ()


def is_jupyterlab_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JUPYTERLAB_AVAILABLE


def jupyterlab_memory_add(text: str, namespace: str = "jupyterlab") -> str:
    """Store a note in the OKTIMAS memory layer under the JupyterLab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jupyterlab_memory_search(query: str, namespace: str = "jupyterlab", k: int = 3) -> list:
    """Search OKTIMAS memory for JupyterLab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jupyterlab_get_info() -> dict:
    """Return JupyterLab integration info for discovery/registry."""
    info = {
        "name": "JupyterLab",
        "repo": "https://github.com/jupyterlab/jupyterlab",
        "license": "BSD-3-Clause",
        "package": "jupyterlab",
        "available": _JUPYTERLAB_AVAILABLE,
        "load_error": _JUPYTERLAB_IMPORT_ERROR,
        "capabilities": [
            "is_jupyterlab_available",
            "jupyterlab_memory_add",
            "jupyterlab_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jupyterlab_available",
    "jupyterlab_memory_add",
    "jupyterlab_memory_search",
    "jupyterlab_get_info",
]

if _JUPYTERLAB_AVAILABLE:
    _logger.info("JupyterLab integration loaded")
else:
    _logger.debug("JupyterLab not available - no-op bridge")
