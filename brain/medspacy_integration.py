"""medspaCy integration for OKTIMAS.

medspaCy (MIT License) [963] — optional Python package bridge with OKTIMAS memory.
https://github.com/medspacy/medspacy

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MEDSPACY_AVAILABLE = False
_MEDSPACY_IMPORT_ERROR = None
try:
    import medspacy  # type: ignore
    _MEDSPACY_AVAILABLE = True
    _MEDSPACY_IMPORT_ERROR = None
except BaseException as exc:
    _MEDSPACY_AVAILABLE = False
    _MEDSPACY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.medspacy")
_ENV_REQUIRED = ()


def is_medspacy_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MEDSPACY_AVAILABLE


def medspacy_memory_add(text: str, namespace: str = "medspacy") -> str:
    """Store a note in the OKTIMAS memory layer under the medspaCy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def medspacy_memory_search(query: str, namespace: str = "medspacy", k: int = 3) -> list:
    """Search OKTIMAS memory for medspaCy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def medspacy_get_info() -> dict:
    """Return medspaCy integration info for discovery/registry."""
    info = {
        "name": "medspaCy",
        "repo": "https://github.com/medspacy/medspacy",
        "license": "MIT License",
        "package": "medspacy",
        "available": _MEDSPACY_AVAILABLE,
        "load_error": _MEDSPACY_IMPORT_ERROR,
        "capabilities": [
            "is_medspacy_available",
            "medspacy_memory_add",
            "medspacy_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_medspacy_available",
    "medspacy_memory_add",
    "medspacy_memory_search",
    "medspacy_get_info",
]

if _MEDSPACY_AVAILABLE:
    _logger.info("medspaCy integration loaded")
else:
    _logger.debug("medspaCy not available - no-op bridge")
