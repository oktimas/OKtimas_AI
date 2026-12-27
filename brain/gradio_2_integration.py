"""Gradio integration for OKTIMAS.

Gradio (unverified) [1201] — optional Python package bridge with OKTIMAS memory.
https://github.com/gradio-app/gradio

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GRADIO_2_AVAILABLE = False
_GRADIO_2_IMPORT_ERROR = None
try:
    import gradio  # type: ignore
    _GRADIO_2_AVAILABLE = True
    _GRADIO_2_IMPORT_ERROR = None
except BaseException as exc:
    _GRADIO_2_AVAILABLE = False
    _GRADIO_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.gradio_2")
_ENV_REQUIRED = ()


def is_gradio_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GRADIO_2_AVAILABLE


def gradio_2_memory_add(text: str, namespace: str = "gradio_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Gradio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gradio_2_memory_search(query: str, namespace: str = "gradio_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Gradio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gradio_2_get_info() -> dict:
    """Return Gradio integration info for discovery/registry."""
    info = {
        "name": "Gradio",
        "repo": "https://github.com/gradio-app/gradio",
        "license": "unverified",
        "package": "gradio",
        "available": _GRADIO_2_AVAILABLE,
        "load_error": _GRADIO_2_IMPORT_ERROR,
        "capabilities": [
            "is_gradio_2_available",
            "gradio_2_memory_add",
            "gradio_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_gradio_2_available",
    "gradio_2_memory_add",
    "gradio_2_memory_search",
    "gradio_2_get_info",
]

if _GRADIO_2_AVAILABLE:
    _logger.info("Gradio integration loaded")
else:
    _logger.debug("Gradio not available - no-op bridge")
