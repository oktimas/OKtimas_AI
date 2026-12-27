"""deepteam integration for OKTIMAS.

deepteam (Apache-2.0) [1487] — optional Python package bridge with OKTIMAS memory.
https://github.com/confident-ai/deepteam

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEPTEAM_AVAILABLE = False
_DEEPTEAM_IMPORT_ERROR = None
try:
    import deepteam  # type: ignore
    _DEEPTEAM_AVAILABLE = True
    _DEEPTEAM_IMPORT_ERROR = None
except BaseException as exc:
    _DEEPTEAM_AVAILABLE = False
    _DEEPTEAM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deepteam")
_ENV_REQUIRED = ()


def is_deepteam_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEPTEAM_AVAILABLE


def deepteam_memory_add(text: str, namespace: str = "deepteam") -> str:
    """Store a note in the OKTIMAS memory layer under the deepteam namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepteam_memory_search(query: str, namespace: str = "deepteam", k: int = 3) -> list:
    """Search OKTIMAS memory for deepteam notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepteam_get_info() -> dict:
    """Return deepteam integration info for discovery/registry."""
    info = {
        "name": "deepteam",
        "repo": "https://github.com/confident-ai/deepteam",
        "license": "Apache-2.0",
        "package": "deepteam",
        "available": _DEEPTEAM_AVAILABLE,
        "load_error": _DEEPTEAM_IMPORT_ERROR,
        "capabilities": [
            "is_deepteam_available",
            "deepteam_memory_add",
            "deepteam_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deepteam_available",
    "deepteam_memory_add",
    "deepteam_memory_search",
    "deepteam_get_info",
]

if _DEEPTEAM_AVAILABLE:
    _logger.info("deepteam integration loaded")
else:
    _logger.debug("deepteam not available - no-op bridge")
