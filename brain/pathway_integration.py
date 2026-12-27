"""Pathway integration for OKTIMAS.

Pathway (Other/Proprietary License) [426] — optional Python package bridge with OKTIMAS memory.
https://github.com/pathwaycom/pathway

License: Other/Proprietary License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PATHWAY_AVAILABLE = False
_PATHWAY_IMPORT_ERROR = None
try:
    import pathway  # type: ignore
    _PATHWAY_AVAILABLE = True
    _PATHWAY_IMPORT_ERROR = None
except BaseException as exc:
    _PATHWAY_AVAILABLE = False
    _PATHWAY_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pathway")
_ENV_REQUIRED = ('PATHWAY_URL',)


def is_pathway_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PATHWAY_AVAILABLE


def pathway_memory_add(text: str, namespace: str = "pathway") -> str:
    """Store a note in the OKTIMAS memory layer under the Pathway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pathway_memory_search(query: str, namespace: str = "pathway", k: int = 3) -> list:
    """Search OKTIMAS memory for Pathway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pathway_get_info() -> dict:
    """Return Pathway integration info for discovery/registry."""
    info = {
        "name": "Pathway",
        "repo": "https://github.com/pathwaycom/pathway",
        "license": "Other/Proprietary License",
        "package": "pathway",
        "available": _PATHWAY_AVAILABLE,
        "load_error": _PATHWAY_IMPORT_ERROR,
        "capabilities": [
            "is_pathway_available",
            "pathway_memory_add",
            "pathway_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pathway_available",
    "pathway_memory_add",
    "pathway_memory_search",
    "pathway_get_info",
]

if _PATHWAY_AVAILABLE:
    _logger.info("Pathway integration loaded")
else:
    _logger.debug("Pathway not available - no-op bridge")
