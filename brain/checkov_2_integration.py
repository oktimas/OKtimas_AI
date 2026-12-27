"""checkov integration for OKTIMAS.

checkov (Apache License 2.0) [1578] — optional Python package bridge with OKTIMAS memory.
https://github.com/bridgecrewio/checkov

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CHECKOV_2_AVAILABLE = False
_CHECKOV_2_IMPORT_ERROR = None
try:
    import checkov  # type: ignore
    _CHECKOV_2_AVAILABLE = True
    _CHECKOV_2_IMPORT_ERROR = None
except BaseException as exc:
    _CHECKOV_2_AVAILABLE = False
    _CHECKOV_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.checkov_2")
_ENV_REQUIRED = ()


def is_checkov_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CHECKOV_2_AVAILABLE


def checkov_2_memory_add(text: str, namespace: str = "checkov_2") -> str:
    """Store a note in the OKTIMAS memory layer under the checkov namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def checkov_2_memory_search(query: str, namespace: str = "checkov_2", k: int = 3) -> list:
    """Search OKTIMAS memory for checkov notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def checkov_2_get_info() -> dict:
    """Return checkov integration info for discovery/registry."""
    info = {
        "name": "checkov",
        "repo": "https://github.com/bridgecrewio/checkov",
        "license": "Apache License 2.0",
        "package": "checkov",
        "available": _CHECKOV_2_AVAILABLE,
        "load_error": _CHECKOV_2_IMPORT_ERROR,
        "capabilities": [
            "is_checkov_2_available",
            "checkov_2_memory_add",
            "checkov_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_checkov_2_available",
    "checkov_2_memory_add",
    "checkov_2_memory_search",
    "checkov_2_get_info",
]

if _CHECKOV_2_AVAILABLE:
    _logger.info("checkov integration loaded")
else:
    _logger.debug("checkov not available - no-op bridge")
