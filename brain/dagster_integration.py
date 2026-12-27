"""dagster integration for OKTIMAS.

dagster (unverified) [1517] — optional Python package bridge with OKTIMAS memory.
https://github.com/dagster-io/dagster

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DAGSTER_AVAILABLE = False
_DAGSTER_IMPORT_ERROR = None
try:
    import dagster  # type: ignore
    _DAGSTER_AVAILABLE = True
    _DAGSTER_IMPORT_ERROR = None
except BaseException as exc:
    _DAGSTER_AVAILABLE = False
    _DAGSTER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dagster")
_ENV_REQUIRED = ()


def is_dagster_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DAGSTER_AVAILABLE


def dagster_memory_add(text: str, namespace: str = "dagster") -> str:
    """Store a note in the OKTIMAS memory layer under the dagster namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dagster_memory_search(query: str, namespace: str = "dagster", k: int = 3) -> list:
    """Search OKTIMAS memory for dagster notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dagster_get_info() -> dict:
    """Return dagster integration info for discovery/registry."""
    info = {
        "name": "dagster",
        "repo": "https://github.com/dagster-io/dagster",
        "license": "unverified",
        "package": "dagster",
        "available": _DAGSTER_AVAILABLE,
        "load_error": _DAGSTER_IMPORT_ERROR,
        "capabilities": [
            "is_dagster_available",
            "dagster_memory_add",
            "dagster_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dagster_available",
    "dagster_memory_add",
    "dagster_memory_search",
    "dagster_get_info",
]

if _DAGSTER_AVAILABLE:
    _logger.info("dagster integration loaded")
else:
    _logger.debug("dagster not available - no-op bridge")
