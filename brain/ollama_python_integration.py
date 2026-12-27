"""Ollama Python integration for OKTIMAS.

Ollama Python (MIT) [B106] — optional Python package bridge with OKTIMAS memory.
https://github.com/ollama/ollama-python

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OLLAMA_PYTHON_AVAILABLE = False
_OLLAMA_PYTHON_IMPORT_ERROR = None
try:
    import ollama  # type: ignore
    _OLLAMA_PYTHON_AVAILABLE = True
    _OLLAMA_PYTHON_IMPORT_ERROR = None
except Exception as exc:
    _OLLAMA_PYTHON_AVAILABLE = False
    _OLLAMA_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ollama_python")
_ENV_REQUIRED = ('OLLAMA_HOST',)


def is_ollama_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OLLAMA_PYTHON_AVAILABLE


def ollama_python_memory_add(text: str, namespace: str = "ollama_python") -> str:
    """Store a note in the OKTIMAS memory layer under the Ollama Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ollama_python_memory_search(query: str, namespace: str = "ollama_python", k: int = 3) -> list:
    """Search OKTIMAS memory for Ollama Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ollama_python_get_info() -> dict:
    """Return Ollama Python integration info for discovery/registry."""
    info = {
        "name": "Ollama Python",
        "repo": "https://github.com/ollama/ollama-python",
        "license": "MIT",
        "package": "ollama",
        "available": _OLLAMA_PYTHON_AVAILABLE,
        "load_error": _OLLAMA_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_ollama_python_available",
            "ollama_python_memory_add",
            "ollama_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ollama_python_available",
    "ollama_python_memory_add",
    "ollama_python_memory_search",
    "ollama_python_get_info",
]

if _OLLAMA_PYTHON_AVAILABLE:
    _logger.info("Ollama Python integration loaded")
else:
    _logger.debug("Ollama Python not available - no-op bridge")
