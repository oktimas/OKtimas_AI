"""salesgpt integration for OKTIMAS.

salesgpt (Apache-2.0) [1560] — optional Python package bridge with OKTIMAS memory.
https://github.com/filip-michalsky/SalesGPT

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SALESGPT_AVAILABLE = False
_SALESGPT_IMPORT_ERROR = None
try:
    import salesgpt  # type: ignore
    _SALESGPT_AVAILABLE = True
    _SALESGPT_IMPORT_ERROR = None
except BaseException as exc:
    _SALESGPT_AVAILABLE = False
    _SALESGPT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.salesgpt")
_ENV_REQUIRED = ()


def is_salesgpt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SALESGPT_AVAILABLE


def salesgpt_memory_add(text: str, namespace: str = "salesgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the salesgpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def salesgpt_memory_search(query: str, namespace: str = "salesgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for salesgpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def salesgpt_get_info() -> dict:
    """Return salesgpt integration info for discovery/registry."""
    info = {
        "name": "salesgpt",
        "repo": "https://github.com/filip-michalsky/SalesGPT",
        "license": "Apache-2.0",
        "package": "SalesGPT",
        "available": _SALESGPT_AVAILABLE,
        "load_error": _SALESGPT_IMPORT_ERROR,
        "capabilities": [
            "is_salesgpt_available",
            "salesgpt_memory_add",
            "salesgpt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_salesgpt_available",
    "salesgpt_memory_add",
    "salesgpt_memory_search",
    "salesgpt_get_info",
]

if _SALESGPT_AVAILABLE:
    _logger.info("salesgpt integration loaded")
else:
    _logger.debug("salesgpt not available - no-op bridge")
