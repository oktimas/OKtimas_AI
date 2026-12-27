"""InterpretML integration for OKTIMAS.

InterpretML (MIT) [B227] — optional Python package bridge with OKTIMAS memory.
https://github.com/interpretml/interpret

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INTERPRETML_AVAILABLE = False
_INTERPRETML_IMPORT_ERROR = None
try:
    import interpret  # type: ignore
    _INTERPRETML_AVAILABLE = True
    _INTERPRETML_IMPORT_ERROR = None
except Exception as exc:
    _INTERPRETML_AVAILABLE = False
    _INTERPRETML_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.interpretml")
_ENV_REQUIRED = ()


def is_interpretml_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INTERPRETML_AVAILABLE


def interpretml_memory_add(text: str, namespace: str = "interpretml") -> str:
    """Store a note in the OKTIMAS memory layer under the InterpretML namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def interpretml_memory_search(query: str, namespace: str = "interpretml", k: int = 3) -> list:
    """Search OKTIMAS memory for InterpretML notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def interpretml_get_info() -> dict:
    """Return InterpretML integration info for discovery/registry."""
    info = {
        "name": "InterpretML",
        "repo": "https://github.com/interpretml/interpret",
        "license": "MIT",
        "package": "interpret",
        "available": _INTERPRETML_AVAILABLE,
        "load_error": _INTERPRETML_IMPORT_ERROR,
        "capabilities": [
            "is_interpretml_available",
            "interpretml_memory_add",
            "interpretml_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_interpretml_available",
    "interpretml_memory_add",
    "interpretml_memory_search",
    "interpretml_get_info",
]

if _INTERPRETML_AVAILABLE:
    _logger.info("InterpretML integration loaded")
else:
    _logger.debug("InterpretML not available - no-op bridge")
