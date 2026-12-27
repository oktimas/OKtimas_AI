"""xFormers integration for OKTIMAS.

xFormers (BSD-3-Clause) [B161] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/xformers

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_XFORMERS_AVAILABLE = False
_XFORMERS_IMPORT_ERROR = None
try:
    import xformers  # type: ignore
    _XFORMERS_AVAILABLE = True
    _XFORMERS_IMPORT_ERROR = None
except Exception as exc:
    _XFORMERS_AVAILABLE = False
    _XFORMERS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.xformers")
_ENV_REQUIRED = ()


def is_xformers_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _XFORMERS_AVAILABLE


def xformers_memory_add(text: str, namespace: str = "xformers") -> str:
    """Store a note in the OKTIMAS memory layer under the xFormers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xformers_memory_search(query: str, namespace: str = "xformers", k: int = 3) -> list:
    """Search OKTIMAS memory for xFormers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xformers_get_info() -> dict:
    """Return xFormers integration info for discovery/registry."""
    info = {
        "name": "xFormers",
        "repo": "https://github.com/facebookresearch/xformers",
        "license": "BSD-3-Clause",
        "package": "xformers",
        "available": _XFORMERS_AVAILABLE,
        "load_error": _XFORMERS_IMPORT_ERROR,
        "capabilities": [
            "is_xformers_available",
            "xformers_memory_add",
            "xformers_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_xformers_available",
    "xformers_memory_add",
    "xformers_memory_search",
    "xformers_get_info",
]

if _XFORMERS_AVAILABLE:
    _logger.info("xFormers integration loaded")
else:
    _logger.debug("xFormers not available - no-op bridge")
