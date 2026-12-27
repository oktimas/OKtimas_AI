"""Deepchecks integration for OKTIMAS.

Deepchecks (AGPL-3.0) [B245] — optional Python package bridge with OKTIMAS memory.
https://github.com/deepchecks/deepchecks

License: AGPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEPCHECKS_AVAILABLE = False
_DEEPCHECKS_IMPORT_ERROR = None
try:
    import deepchecks  # type: ignore
    _DEEPCHECKS_AVAILABLE = True
    _DEEPCHECKS_IMPORT_ERROR = None
except Exception as exc:
    _DEEPCHECKS_AVAILABLE = False
    _DEEPCHECKS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deepchecks")
_ENV_REQUIRED = ()


def is_deepchecks_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEPCHECKS_AVAILABLE


def deepchecks_memory_add(text: str, namespace: str = "deepchecks") -> str:
    """Store a note in the OKTIMAS memory layer under the Deepchecks namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepchecks_memory_search(query: str, namespace: str = "deepchecks", k: int = 3) -> list:
    """Search OKTIMAS memory for Deepchecks notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepchecks_get_info() -> dict:
    """Return Deepchecks integration info for discovery/registry."""
    info = {
        "name": "Deepchecks",
        "repo": "https://github.com/deepchecks/deepchecks",
        "license": "AGPL-3.0",
        "package": "deepchecks",
        "available": _DEEPCHECKS_AVAILABLE,
        "load_error": _DEEPCHECKS_IMPORT_ERROR,
        "capabilities": [
            "is_deepchecks_available",
            "deepchecks_memory_add",
            "deepchecks_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deepchecks_available",
    "deepchecks_memory_add",
    "deepchecks_memory_search",
    "deepchecks_get_info",
]

if _DEEPCHECKS_AVAILABLE:
    _logger.info("Deepchecks integration loaded")
else:
    _logger.debug("Deepchecks not available - no-op bridge")
