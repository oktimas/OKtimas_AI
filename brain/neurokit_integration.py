"""NeuroKit2 integration for OKTIMAS.

NeuroKit2 (MIT) [943] — optional Python package bridge with OKTIMAS memory.
https://github.com/neuropsychology/NeuroKit

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NEUROKIT_AVAILABLE = False
_NEUROKIT_IMPORT_ERROR = None
try:
    import neurokit2  # type: ignore
    _NEUROKIT_AVAILABLE = True
    _NEUROKIT_IMPORT_ERROR = None
except BaseException as exc:
    _NEUROKIT_AVAILABLE = False
    _NEUROKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.neurokit")
_ENV_REQUIRED = ()


def is_neurokit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NEUROKIT_AVAILABLE


def neurokit_memory_add(text: str, namespace: str = "neurokit") -> str:
    """Store a note in the OKTIMAS memory layer under the NeuroKit2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def neurokit_memory_search(query: str, namespace: str = "neurokit", k: int = 3) -> list:
    """Search OKTIMAS memory for NeuroKit2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def neurokit_get_info() -> dict:
    """Return NeuroKit2 integration info for discovery/registry."""
    info = {
        "name": "NeuroKit2",
        "repo": "https://github.com/neuropsychology/NeuroKit",
        "license": "MIT",
        "package": "neurokit2",
        "available": _NEUROKIT_AVAILABLE,
        "load_error": _NEUROKIT_IMPORT_ERROR,
        "capabilities": [
            "is_neurokit_available",
            "neurokit_memory_add",
            "neurokit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_neurokit_available",
    "neurokit_memory_add",
    "neurokit_memory_search",
    "neurokit_get_info",
]

if _NEUROKIT_AVAILABLE:
    _logger.info("NeuroKit2 integration loaded")
else:
    _logger.debug("NeuroKit2 not available - no-op bridge")
