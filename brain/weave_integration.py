"""Weave integration for OKTIMAS.

Weave (Apache Software License) [324] — optional Python package bridge with OKTIMAS memory.
https://github.com/wandb/weave

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_WEAVE_AVAILABLE = False
_WEAVE_IMPORT_ERROR = None
try:
    import weave  # type: ignore
    _WEAVE_AVAILABLE = True
    _WEAVE_IMPORT_ERROR = None
except BaseException as exc:
    _WEAVE_AVAILABLE = False
    _WEAVE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.weave")
_ENV_REQUIRED = ('WEAVE_URL',)


def is_weave_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _WEAVE_AVAILABLE


def weave_memory_add(text: str, namespace: str = "weave") -> str:
    """Store a note in the OKTIMAS memory layer under the Weave namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def weave_memory_search(query: str, namespace: str = "weave", k: int = 3) -> list:
    """Search OKTIMAS memory for Weave notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def weave_get_info() -> dict:
    """Return Weave integration info for discovery/registry."""
    info = {
        "name": "Weave",
        "repo": "https://github.com/wandb/weave",
        "license": "Apache Software License",
        "package": "weave",
        "available": _WEAVE_AVAILABLE,
        "load_error": _WEAVE_IMPORT_ERROR,
        "capabilities": [
            "is_weave_available",
            "weave_memory_add",
            "weave_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_weave_available",
    "weave_memory_add",
    "weave_memory_search",
    "weave_get_info",
]

if _WEAVE_AVAILABLE:
    _logger.info("Weave integration loaded")
else:
    _logger.debug("Weave not available - no-op bridge")
