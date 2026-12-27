"""samuelduchesne/archetypal integration for OKTIMAS.

samuelduchesne/archetypal (MIT) [1298] — optional Python package bridge with OKTIMAS memory.
https://github.com/samuelduchesne/archetypal

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ARCHETYPAL_AVAILABLE = False
_ARCHETYPAL_IMPORT_ERROR = None
try:
    import archetypal  # type: ignore
    _ARCHETYPAL_AVAILABLE = True
    _ARCHETYPAL_IMPORT_ERROR = None
except BaseException as exc:
    _ARCHETYPAL_AVAILABLE = False
    _ARCHETYPAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.archetypal")
_ENV_REQUIRED = ()


def is_archetypal_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ARCHETYPAL_AVAILABLE


def archetypal_memory_add(text: str, namespace: str = "archetypal") -> str:
    """Store a note in the OKTIMAS memory layer under the samuelduchesne/archetypal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def archetypal_memory_search(query: str, namespace: str = "archetypal", k: int = 3) -> list:
    """Search OKTIMAS memory for samuelduchesne/archetypal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def archetypal_get_info() -> dict:
    """Return samuelduchesne/archetypal integration info for discovery/registry."""
    info = {
        "name": "samuelduchesne/archetypal",
        "repo": "https://github.com/samuelduchesne/archetypal",
        "license": "MIT",
        "package": "archetypal",
        "available": _ARCHETYPAL_AVAILABLE,
        "load_error": _ARCHETYPAL_IMPORT_ERROR,
        "capabilities": [
            "is_archetypal_available",
            "archetypal_memory_add",
            "archetypal_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_archetypal_available",
    "archetypal_memory_add",
    "archetypal_memory_search",
    "archetypal_get_info",
]

if _ARCHETYPAL_AVAILABLE:
    _logger.info("samuelduchesne/archetypal integration loaded")
else:
    _logger.debug("samuelduchesne/archetypal not available - no-op bridge")
