"""autoevals integration for OKTIMAS.

autoevals (MIT) [B237] — optional Python package bridge with OKTIMAS memory.
https://github.com/braintrustdata/autoevals

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AUTOEVALS_AVAILABLE = False
_AUTOEVALS_IMPORT_ERROR = None
try:
    import autoevals  # type: ignore
    _AUTOEVALS_AVAILABLE = True
    _AUTOEVALS_IMPORT_ERROR = None
except Exception as exc:
    _AUTOEVALS_AVAILABLE = False
    _AUTOEVALS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.autoevals")
_ENV_REQUIRED = ()


def is_autoevals_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AUTOEVALS_AVAILABLE


def autoevals_memory_add(text: str, namespace: str = "autoevals") -> str:
    """Store a note in the OKTIMAS memory layer under the autoevals namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoevals_memory_search(query: str, namespace: str = "autoevals", k: int = 3) -> list:
    """Search OKTIMAS memory for autoevals notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoevals_get_info() -> dict:
    """Return autoevals integration info for discovery/registry."""
    info = {
        "name": "autoevals",
        "repo": "https://github.com/braintrustdata/autoevals",
        "license": "MIT",
        "package": "autoevals",
        "available": _AUTOEVALS_AVAILABLE,
        "load_error": _AUTOEVALS_IMPORT_ERROR,
        "capabilities": [
            "is_autoevals_available",
            "autoevals_memory_add",
            "autoevals_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_autoevals_available",
    "autoevals_memory_add",
    "autoevals_memory_search",
    "autoevals_get_info",
]

if _AUTOEVALS_AVAILABLE:
    _logger.info("autoevals integration loaded")
else:
    _logger.debug("autoevals not available - no-op bridge")
