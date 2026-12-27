"""semantica integration for OKTIMAS.

semantica (MIT) [25] — optional Python package bridge with OKTIMAS memory.
https://github.com/semantica-agi/semantica

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SEMANTICA_AVAILABLE = False
_SEMANTICA_IMPORT_ERROR = None
try:
    import semantica  # type: ignore
    _SEMANTICA_AVAILABLE = True
    _SEMANTICA_IMPORT_ERROR = None
except BaseException as exc:
    _SEMANTICA_AVAILABLE = False
    _SEMANTICA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.semantica")
_ENV_REQUIRED = ('SEMANTICA_URL',)


def is_semantica_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SEMANTICA_AVAILABLE


def semantica_memory_add(text: str, namespace: str = "semantica") -> str:
    """Store a note in the OKTIMAS memory layer under the semantica namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def semantica_memory_search(query: str, namespace: str = "semantica", k: int = 3) -> list:
    """Search OKTIMAS memory for semantica notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def semantica_get_info() -> dict:
    """Return semantica integration info for discovery/registry."""
    info = {
        "name": "semantica",
        "repo": "https://github.com/semantica-agi/semantica",
        "license": "MIT",
        "package": "semantica",
        "available": _SEMANTICA_AVAILABLE,
        "load_error": _SEMANTICA_IMPORT_ERROR,
        "capabilities": [
            "is_semantica_available",
            "semantica_memory_add",
            "semantica_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_semantica_available",
    "semantica_memory_add",
    "semantica_memory_search",
    "semantica_get_info",
]

if _SEMANTICA_AVAILABLE:
    _logger.info("semantica integration loaded")
else:
    _logger.debug("semantica not available - no-op bridge")
