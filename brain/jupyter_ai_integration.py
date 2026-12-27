"""Jupyter AI integration for OKTIMAS.

Jupyter AI (BSD-3-Clause) [B343] — optional Python package bridge with OKTIMAS memory.
https://github.com/jupyterlab/jupyter-ai

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_JUPYTER_AI_AVAILABLE = False
_JUPYTER_AI_IMPORT_ERROR = None
try:
    import jupyter_ai  # type: ignore
    _JUPYTER_AI_AVAILABLE = True
    _JUPYTER_AI_IMPORT_ERROR = None
except Exception as exc:
    _JUPYTER_AI_AVAILABLE = False
    _JUPYTER_AI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.jupyter_ai")
_ENV_REQUIRED = ()


def is_jupyter_ai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _JUPYTER_AI_AVAILABLE


def jupyter_ai_memory_add(text: str, namespace: str = "jupyter_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the Jupyter AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jupyter_ai_memory_search(query: str, namespace: str = "jupyter_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for Jupyter AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jupyter_ai_get_info() -> dict:
    """Return Jupyter AI integration info for discovery/registry."""
    info = {
        "name": "Jupyter AI",
        "repo": "https://github.com/jupyterlab/jupyter-ai",
        "license": "BSD-3-Clause",
        "package": "jupyter-ai",
        "available": _JUPYTER_AI_AVAILABLE,
        "load_error": _JUPYTER_AI_IMPORT_ERROR,
        "capabilities": [
            "is_jupyter_ai_available",
            "jupyter_ai_memory_add",
            "jupyter_ai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_jupyter_ai_available",
    "jupyter_ai_memory_add",
    "jupyter_ai_memory_search",
    "jupyter_ai_get_info",
]

if _JUPYTER_AI_AVAILABLE:
    _logger.info("Jupyter AI integration loaded")
else:
    _logger.debug("Jupyter AI not available - no-op bridge")
