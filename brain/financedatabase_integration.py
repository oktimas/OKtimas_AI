"""FinanceDatabase integration for OKTIMAS.

FinanceDatabase (MIT) [596] — optional Python package bridge with OKTIMAS memory.
https://github.com/JerBouma/FinanceDatabase

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FINANCEDATABASE_AVAILABLE = False
_FINANCEDATABASE_IMPORT_ERROR = None
try:
    import financedatabase  # type: ignore
    _FINANCEDATABASE_AVAILABLE = True
    _FINANCEDATABASE_IMPORT_ERROR = None
except BaseException as exc:
    _FINANCEDATABASE_AVAILABLE = False
    _FINANCEDATABASE_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.financedatabase")
_ENV_REQUIRED = ()


def is_financedatabase_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FINANCEDATABASE_AVAILABLE


def financedatabase_memory_add(text: str, namespace: str = "financedatabase") -> str:
    """Store a note in the OKTIMAS memory layer under the FinanceDatabase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def financedatabase_memory_search(query: str, namespace: str = "financedatabase", k: int = 3) -> list:
    """Search OKTIMAS memory for FinanceDatabase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def financedatabase_get_info() -> dict:
    """Return FinanceDatabase integration info for discovery/registry."""
    info = {
        "name": "FinanceDatabase",
        "repo": "https://github.com/JerBouma/FinanceDatabase",
        "license": "MIT",
        "package": "financedatabase",
        "available": _FINANCEDATABASE_AVAILABLE,
        "load_error": _FINANCEDATABASE_IMPORT_ERROR,
        "capabilities": [
            "is_financedatabase_available",
            "financedatabase_memory_add",
            "financedatabase_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_financedatabase_available",
    "financedatabase_memory_add",
    "financedatabase_memory_search",
    "financedatabase_get_info",
]

if _FINANCEDATABASE_AVAILABLE:
    _logger.info("FinanceDatabase integration loaded")
else:
    _logger.debug("FinanceDatabase not available - no-op bridge")
