"""celesto integration for OKTIMAS.

celesto (Apache-2.0) [45] — optional Python package bridge with OKTIMAS memory.
https://github.com/CelestoAI/celesto

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CELESTO_I_AVAILABLE = False
_CELESTO_I_IMPORT_ERROR = None
try:
    import celesto  # type: ignore
    _CELESTO_I_AVAILABLE = True
    _CELESTO_I_IMPORT_ERROR = None
except BaseException as exc:
    _CELESTO_I_AVAILABLE = False
    _CELESTO_I_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.celesto_i")
_ENV_REQUIRED = ('CELESTO_I_URL',)


def is_celesto_i_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CELESTO_I_AVAILABLE


def celesto_i_memory_add(text: str, namespace: str = "celesto_i") -> str:
    """Store a note in the OKTIMAS memory layer under the celesto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def celesto_i_memory_search(query: str, namespace: str = "celesto_i", k: int = 3) -> list:
    """Search OKTIMAS memory for celesto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def celesto_i_get_info() -> dict:
    """Return celesto integration info for discovery/registry."""
    info = {
        "name": "celesto",
        "repo": "https://github.com/CelestoAI/celesto",
        "license": "Apache-2.0",
        "package": "celesto",
        "available": _CELESTO_I_AVAILABLE,
        "load_error": _CELESTO_I_IMPORT_ERROR,
        "capabilities": [
            "is_celesto_i_available",
            "celesto_i_memory_add",
            "celesto_i_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_celesto_i_available",
    "celesto_i_memory_add",
    "celesto_i_memory_search",
    "celesto_i_get_info",
]

if _CELESTO_I_AVAILABLE:
    _logger.info("celesto integration loaded")
else:
    _logger.debug("celesto not available - no-op bridge")
