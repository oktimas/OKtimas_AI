"""Arize Phoenix integration for OKTIMAS.

Arize Phoenix (Elastic-2.0) [1178] — optional Python package bridge with OKTIMAS memory.
https://github.com/Arize-ai/phoenix

License: Elastic-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PHOENIX_2_AVAILABLE = False
_PHOENIX_2_IMPORT_ERROR = None
try:
    import arize_phoenix  # type: ignore
    _PHOENIX_2_AVAILABLE = True
    _PHOENIX_2_IMPORT_ERROR = None
except BaseException as exc:
    _PHOENIX_2_AVAILABLE = False
    _PHOENIX_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.phoenix_2")
_ENV_REQUIRED = ()


def is_phoenix_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PHOENIX_2_AVAILABLE


def phoenix_2_memory_add(text: str, namespace: str = "phoenix_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Arize Phoenix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phoenix_2_memory_search(query: str, namespace: str = "phoenix_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Arize Phoenix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phoenix_2_get_info() -> dict:
    """Return Arize Phoenix integration info for discovery/registry."""
    info = {
        "name": "Arize Phoenix",
        "repo": "https://github.com/Arize-ai/phoenix",
        "license": "Elastic-2.0",
        "package": "arize-phoenix",
        "available": _PHOENIX_2_AVAILABLE,
        "load_error": _PHOENIX_2_IMPORT_ERROR,
        "capabilities": [
            "is_phoenix_2_available",
            "phoenix_2_memory_add",
            "phoenix_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_phoenix_2_available",
    "phoenix_2_memory_add",
    "phoenix_2_memory_search",
    "phoenix_2_get_info",
]

if _PHOENIX_2_AVAILABLE:
    _logger.info("Arize Phoenix integration loaded")
else:
    _logger.debug("Arize Phoenix not available - no-op bridge")
