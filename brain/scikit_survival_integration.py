"""scikit-survival integration for OKTIMAS.

scikit-survival (unverified) [971] — optional Python package bridge with OKTIMAS memory.
https://github.com/sebp/scikit-survival

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCIKIT_SURVIVAL_AVAILABLE = False
_SCIKIT_SURVIVAL_IMPORT_ERROR = None
try:
    import sksurv  # type: ignore
    _SCIKIT_SURVIVAL_AVAILABLE = True
    _SCIKIT_SURVIVAL_IMPORT_ERROR = None
except BaseException as exc:
    _SCIKIT_SURVIVAL_AVAILABLE = False
    _SCIKIT_SURVIVAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scikit_survival")
_ENV_REQUIRED = ()


def is_scikit_survival_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCIKIT_SURVIVAL_AVAILABLE


def scikit_survival_memory_add(text: str, namespace: str = "scikit_survival") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-survival namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_survival_memory_search(query: str, namespace: str = "scikit_survival", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-survival notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_survival_get_info() -> dict:
    """Return scikit-survival integration info for discovery/registry."""
    info = {
        "name": "scikit-survival",
        "repo": "https://github.com/sebp/scikit-survival",
        "license": "unverified",
        "package": "scikit-survival",
        "available": _SCIKIT_SURVIVAL_AVAILABLE,
        "load_error": _SCIKIT_SURVIVAL_IMPORT_ERROR,
        "capabilities": [
            "is_scikit_survival_available",
            "scikit_survival_memory_add",
            "scikit_survival_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scikit_survival_available",
    "scikit_survival_memory_add",
    "scikit_survival_memory_search",
    "scikit_survival_get_info",
]

if _SCIKIT_SURVIVAL_AVAILABLE:
    _logger.info("scikit-survival integration loaded")
else:
    _logger.debug("scikit-survival not available - no-op bridge")
