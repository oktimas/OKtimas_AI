"""Riskfolio-Lib integration for OKTIMAS.

Portfolio optimisation and risk-parity models.
https://github.com/dcajasn/Riskfolio-Lib

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_RISKFOLIO_AVAILABLE = False
_RISKFOLIO_IMPORT_ERROR = None
try:
    import riskfolio  # type: ignore
    _RISKFOLIO_AVAILABLE = True
    _RISKFOLIO_IMPORT_ERROR = None
except Exception as exc:
    _RISKFOLIO_AVAILABLE = False
    _RISKFOLIO_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.riskfolio")
_ENV_REQUIRED = ()


def is_riskfolio_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _RISKFOLIO_AVAILABLE


def riskfolio_memory_add(text: str, namespace: str = "riskfolio") -> str:
    """Store a note in the OKTIMAS memory layer under the Riskfolio-Lib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def riskfolio_memory_search(query: str, namespace: str = "riskfolio", k: int = 3) -> list:
    """Search OKTIMAS memory for Riskfolio-Lib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def riskfolio_get_info() -> dict:
    """Return Riskfolio-Lib integration info for discovery/registry."""
    info = {
        "name": "Riskfolio-Lib",
        "repo": "https://github.com/dcajasn/Riskfolio-Lib",
        "license": "BSD-3-Clause",
        "package": "Riskfolio-Lib",
        "available": _RISKFOLIO_AVAILABLE,
        "load_error": _RISKFOLIO_IMPORT_ERROR,
        "capabilities": [
            "is_riskfolio_available",
            "riskfolio_memory_add",
            "riskfolio_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_riskfolio_available",
    "riskfolio_memory_add",
    "riskfolio_memory_search",
    "riskfolio_get_info",
]

if _RISKFOLIO_AVAILABLE:
    _logger.info("Riskfolio-Lib integration loaded")
else:
    _logger.debug("Riskfolio-Lib not available - no-op bridge")
