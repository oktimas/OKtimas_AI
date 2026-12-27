"""great_expectations integration for OKTIMAS.

great_expectations (Apache-2.0) [1386] — optional Python package bridge with OKTIMAS memory.
https://github.com/fivetran/great_expectations

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GREAT_EXPECTATIONS_2_AVAILABLE = False
_GREAT_EXPECTATIONS_2_IMPORT_ERROR = None
try:
    import great_expectations  # type: ignore
    _GREAT_EXPECTATIONS_2_AVAILABLE = True
    _GREAT_EXPECTATIONS_2_IMPORT_ERROR = None
except BaseException as exc:
    _GREAT_EXPECTATIONS_2_AVAILABLE = False
    _GREAT_EXPECTATIONS_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.great_expectations_2")
_ENV_REQUIRED = ()


def is_great_expectations_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GREAT_EXPECTATIONS_2_AVAILABLE


def great_expectations_2_memory_add(text: str, namespace: str = "great_expectations_2") -> str:
    """Store a note in the OKTIMAS memory layer under the great_expectations namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def great_expectations_2_memory_search(query: str, namespace: str = "great_expectations_2", k: int = 3) -> list:
    """Search OKTIMAS memory for great_expectations notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def great_expectations_2_get_info() -> dict:
    """Return great_expectations integration info for discovery/registry."""
    info = {
        "name": "great_expectations",
        "repo": "https://github.com/fivetran/great_expectations",
        "license": "Apache-2.0",
        "package": "great-expectations",
        "available": _GREAT_EXPECTATIONS_2_AVAILABLE,
        "load_error": _GREAT_EXPECTATIONS_2_IMPORT_ERROR,
        "capabilities": [
            "is_great_expectations_2_available",
            "great_expectations_2_memory_add",
            "great_expectations_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_great_expectations_2_available",
    "great_expectations_2_memory_add",
    "great_expectations_2_memory_search",
    "great_expectations_2_get_info",
]

if _GREAT_EXPECTATIONS_2_AVAILABLE:
    _logger.info("great_expectations integration loaded")
else:
    _logger.debug("great_expectations not available - no-op bridge")
