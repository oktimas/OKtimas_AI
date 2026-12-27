"""scikit-learn integration for OKTIMAS.

scikit-learn (unverified) [1160] — optional Python package bridge with OKTIMAS memory.
https://github.com/scikit-learn/scikit-learn

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SCIKIT_LEARN_2_AVAILABLE = False
_SCIKIT_LEARN_2_IMPORT_ERROR = None
try:
    import scikit_learn  # type: ignore
    _SCIKIT_LEARN_2_AVAILABLE = True
    _SCIKIT_LEARN_2_IMPORT_ERROR = None
except BaseException as exc:
    _SCIKIT_LEARN_2_AVAILABLE = False
    _SCIKIT_LEARN_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.scikit_learn_2")
_ENV_REQUIRED = ()


def is_scikit_learn_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SCIKIT_LEARN_2_AVAILABLE


def scikit_learn_2_memory_add(text: str, namespace: str = "scikit_learn_2") -> str:
    """Store a note in the OKTIMAS memory layer under the scikit-learn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def scikit_learn_2_memory_search(query: str, namespace: str = "scikit_learn_2", k: int = 3) -> list:
    """Search OKTIMAS memory for scikit-learn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def scikit_learn_2_get_info() -> dict:
    """Return scikit-learn integration info for discovery/registry."""
    info = {
        "name": "scikit-learn",
        "repo": "https://github.com/scikit-learn/scikit-learn",
        "license": "unverified",
        "package": "scikit-learn",
        "available": _SCIKIT_LEARN_2_AVAILABLE,
        "load_error": _SCIKIT_LEARN_2_IMPORT_ERROR,
        "capabilities": [
            "is_scikit_learn_2_available",
            "scikit_learn_2_memory_add",
            "scikit_learn_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_scikit_learn_2_available",
    "scikit_learn_2_memory_add",
    "scikit_learn_2_memory_search",
    "scikit_learn_2_get_info",
]

if _SCIKIT_LEARN_2_AVAILABLE:
    _logger.info("scikit-learn integration loaded")
else:
    _logger.debug("scikit-learn not available - no-op bridge")
