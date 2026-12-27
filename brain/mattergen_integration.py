"""MatterGen integration for OKTIMAS.

MatterGen (unverified) [1028] — optional Python package bridge with OKTIMAS memory.
https://github.com/microsoft/mattergen

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MATTERGEN_AVAILABLE = False
_MATTERGEN_IMPORT_ERROR = None
try:
    import mattergen  # type: ignore
    _MATTERGEN_AVAILABLE = True
    _MATTERGEN_IMPORT_ERROR = None
except BaseException as exc:
    _MATTERGEN_AVAILABLE = False
    _MATTERGEN_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mattergen")
_ENV_REQUIRED = ()


def is_mattergen_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MATTERGEN_AVAILABLE


def mattergen_memory_add(text: str, namespace: str = "mattergen") -> str:
    """Store a note in the OKTIMAS memory layer under the MatterGen namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mattergen_memory_search(query: str, namespace: str = "mattergen", k: int = 3) -> list:
    """Search OKTIMAS memory for MatterGen notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mattergen_get_info() -> dict:
    """Return MatterGen integration info for discovery/registry."""
    info = {
        "name": "MatterGen",
        "repo": "https://github.com/microsoft/mattergen",
        "license": "unverified",
        "package": "mattergen",
        "available": _MATTERGEN_AVAILABLE,
        "load_error": _MATTERGEN_IMPORT_ERROR,
        "capabilities": [
            "is_mattergen_available",
            "mattergen_memory_add",
            "mattergen_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mattergen_available",
    "mattergen_memory_add",
    "mattergen_memory_search",
    "mattergen_get_info",
]

if _MATTERGEN_AVAILABLE:
    _logger.info("MatterGen integration loaded")
else:
    _logger.debug("MatterGen not available - no-op bridge")
