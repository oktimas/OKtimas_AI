"""Kraken integration for OKTIMAS.

Kraken (Apache Software License) [667] — optional Python package bridge with OKTIMAS memory.
https://github.com/mittagessen/kraken

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_KRAKEN_AVAILABLE = False
_KRAKEN_IMPORT_ERROR = None
try:
    import kraken  # type: ignore
    _KRAKEN_AVAILABLE = True
    _KRAKEN_IMPORT_ERROR = None
except BaseException as exc:
    _KRAKEN_AVAILABLE = False
    _KRAKEN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.kraken")
_ENV_REQUIRED = ()


def is_kraken_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _KRAKEN_AVAILABLE


def kraken_memory_add(text: str, namespace: str = "kraken") -> str:
    """Store a note in the OKTIMAS memory layer under the Kraken namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kraken_memory_search(query: str, namespace: str = "kraken", k: int = 3) -> list:
    """Search OKTIMAS memory for Kraken notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kraken_get_info() -> dict:
    """Return Kraken integration info for discovery/registry."""
    info = {
        "name": "Kraken",
        "repo": "https://github.com/mittagessen/kraken",
        "license": "Apache Software License",
        "package": "kraken",
        "available": _KRAKEN_AVAILABLE,
        "load_error": _KRAKEN_IMPORT_ERROR,
        "capabilities": [
            "is_kraken_available",
            "kraken_memory_add",
            "kraken_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_kraken_available",
    "kraken_memory_add",
    "kraken_memory_search",
    "kraken_get_info",
]

if _KRAKEN_AVAILABLE:
    _logger.info("Kraken integration loaded")
else:
    _logger.debug("Kraken not available - no-op bridge")
