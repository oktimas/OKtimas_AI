"""Vocode integration for OKTIMAS.

Vocode (MIT) [702] — optional Python package bridge with OKTIMAS memory.
https://github.com/vocodedev/vocode-core

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VOCODE_PYTHON_AVAILABLE = False
_VOCODE_PYTHON_IMPORT_ERROR = None
try:
    import vocode  # type: ignore
    _VOCODE_PYTHON_AVAILABLE = True
    _VOCODE_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _VOCODE_PYTHON_AVAILABLE = False
    _VOCODE_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.vocode_python")
_ENV_REQUIRED = ()


def is_vocode_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VOCODE_PYTHON_AVAILABLE


def vocode_python_memory_add(text: str, namespace: str = "vocode_python") -> str:
    """Store a note in the OKTIMAS memory layer under the Vocode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vocode_python_memory_search(query: str, namespace: str = "vocode_python", k: int = 3) -> list:
    """Search OKTIMAS memory for Vocode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vocode_python_get_info() -> dict:
    """Return Vocode integration info for discovery/registry."""
    info = {
        "name": "Vocode",
        "repo": "https://github.com/vocodedev/vocode-core",
        "license": "MIT",
        "package": "vocode",
        "available": _VOCODE_PYTHON_AVAILABLE,
        "load_error": _VOCODE_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_vocode_python_available",
            "vocode_python_memory_add",
            "vocode_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_vocode_python_available",
    "vocode_python_memory_add",
    "vocode_python_memory_search",
    "vocode_python_get_info",
]

if _VOCODE_PYTHON_AVAILABLE:
    _logger.info("Vocode integration loaded")
else:
    _logger.debug("Vocode not available - no-op bridge")
