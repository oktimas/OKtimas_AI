"""QuantStats integration for OKTIMAS.

QuantStats (Apache Software License) [583] — optional Python package bridge with OKTIMAS memory.
https://github.com/ranaroussi/quantstats

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QUANTSTATS_AVAILABLE = False
_QUANTSTATS_IMPORT_ERROR = None
try:
    import quantstats  # type: ignore
    _QUANTSTATS_AVAILABLE = True
    _QUANTSTATS_IMPORT_ERROR = None
except BaseException as exc:
    _QUANTSTATS_AVAILABLE = False
    _QUANTSTATS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.quantstats")
_ENV_REQUIRED = ()


def is_quantstats_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QUANTSTATS_AVAILABLE


def quantstats_memory_add(text: str, namespace: str = "quantstats") -> str:
    """Store a note in the OKTIMAS memory layer under the QuantStats namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def quantstats_memory_search(query: str, namespace: str = "quantstats", k: int = 3) -> list:
    """Search OKTIMAS memory for QuantStats notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def quantstats_get_info() -> dict:
    """Return QuantStats integration info for discovery/registry."""
    info = {
        "name": "QuantStats",
        "repo": "https://github.com/ranaroussi/quantstats",
        "license": "Apache Software License",
        "package": "quantstats",
        "available": _QUANTSTATS_AVAILABLE,
        "load_error": _QUANTSTATS_IMPORT_ERROR,
        "capabilities": [
            "is_quantstats_available",
            "quantstats_memory_add",
            "quantstats_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_quantstats_available",
    "quantstats_memory_add",
    "quantstats_memory_search",
    "quantstats_get_info",
]

if _QUANTSTATS_AVAILABLE:
    _logger.info("QuantStats integration loaded")
else:
    _logger.debug("QuantStats not available - no-op bridge")
