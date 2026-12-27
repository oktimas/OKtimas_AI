"""Open Babel integration for OKTIMAS.

Open Babel (GPL-2.0-only) [983] — optional Python package bridge with OKTIMAS memory.
https://github.com/openbabel/openbabel

License: GPL-2.0-only. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_OPENBABEL_AVAILABLE = False
_OPENBABEL_IMPORT_ERROR = None
try:
    import openbabel  # type: ignore
    _OPENBABEL_AVAILABLE = True
    _OPENBABEL_IMPORT_ERROR = None
except BaseException as exc:
    _OPENBABEL_AVAILABLE = False
    _OPENBABEL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.openbabel")
_ENV_REQUIRED = ()


def is_openbabel_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _OPENBABEL_AVAILABLE


def openbabel_memory_add(text: str, namespace: str = "openbabel") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Babel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbabel_memory_search(query: str, namespace: str = "openbabel", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Babel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbabel_get_info() -> dict:
    """Return Open Babel integration info for discovery/registry."""
    info = {
        "name": "Open Babel",
        "repo": "https://github.com/openbabel/openbabel",
        "license": "GPL-2.0-only",
        "package": "openbabel",
        "available": _OPENBABEL_AVAILABLE,
        "load_error": _OPENBABEL_IMPORT_ERROR,
        "capabilities": [
            "is_openbabel_available",
            "openbabel_memory_add",
            "openbabel_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_openbabel_available",
    "openbabel_memory_add",
    "openbabel_memory_search",
    "openbabel_get_info",
]

if _OPENBABEL_AVAILABLE:
    _logger.info("Open Babel integration loaded")
else:
    _logger.debug("Open Babel not available - no-op bridge")
