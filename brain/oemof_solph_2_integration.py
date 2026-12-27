"""oemof/oemof-solph integration for OKTIMAS.

oemof/oemof-solph (unverified) [1300] — optional Python package bridge with OKTIMAS memory.
https://github.com/oemof/oemof-solph

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OEMOF_SOLPH_2_AVAILABLE = False
_OEMOF_SOLPH_2_IMPORT_ERROR = None
try:
    import oemof.solph  # type: ignore
    _OEMOF_SOLPH_2_AVAILABLE = True
    _OEMOF_SOLPH_2_IMPORT_ERROR = None
except BaseException as exc:
    _OEMOF_SOLPH_2_AVAILABLE = False
    _OEMOF_SOLPH_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.oemof_solph_2")
_ENV_REQUIRED = ()


def is_oemof_solph_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OEMOF_SOLPH_2_AVAILABLE


def oemof_solph_2_memory_add(text: str, namespace: str = "oemof_solph_2") -> str:
    """Store a note in the OKTIMAS memory layer under the oemof/oemof-solph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oemof_solph_2_memory_search(query: str, namespace: str = "oemof_solph_2", k: int = 3) -> list:
    """Search OKTIMAS memory for oemof/oemof-solph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oemof_solph_2_get_info() -> dict:
    """Return oemof/oemof-solph integration info for discovery/registry."""
    info = {
        "name": "oemof/oemof-solph",
        "repo": "https://github.com/oemof/oemof-solph",
        "license": "unverified",
        "package": "oemof.solph",
        "available": _OEMOF_SOLPH_2_AVAILABLE,
        "load_error": _OEMOF_SOLPH_2_IMPORT_ERROR,
        "capabilities": [
            "is_oemof_solph_2_available",
            "oemof_solph_2_memory_add",
            "oemof_solph_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_oemof_solph_2_available",
    "oemof_solph_2_memory_add",
    "oemof_solph_2_memory_search",
    "oemof_solph_2_get_info",
]

if _OEMOF_SOLPH_2_AVAILABLE:
    _logger.info("oemof/oemof-solph integration loaded")
else:
    _logger.debug("oemof/oemof-solph not available - no-op bridge")
