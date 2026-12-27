"""DGL-LifeSci integration for OKTIMAS.

DGL-LifeSci (APACHE) [975] — optional Python package bridge with OKTIMAS memory.
https://github.com/awslabs/dgl-lifesci

License: APACHE. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DGL_LIFESCI_AVAILABLE = False
_DGL_LIFESCI_IMPORT_ERROR = None
try:
    import dgllife  # type: ignore
    _DGL_LIFESCI_AVAILABLE = True
    _DGL_LIFESCI_IMPORT_ERROR = None
except BaseException as exc:
    _DGL_LIFESCI_AVAILABLE = False
    _DGL_LIFESCI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.dgl_lifesci")
_ENV_REQUIRED = ()


def is_dgl_lifesci_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DGL_LIFESCI_AVAILABLE


def dgl_lifesci_memory_add(text: str, namespace: str = "dgl_lifesci") -> str:
    """Store a note in the OKTIMAS memory layer under the DGL-LifeSci namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dgl_lifesci_memory_search(query: str, namespace: str = "dgl_lifesci", k: int = 3) -> list:
    """Search OKTIMAS memory for DGL-LifeSci notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dgl_lifesci_get_info() -> dict:
    """Return DGL-LifeSci integration info for discovery/registry."""
    info = {
        "name": "DGL-LifeSci",
        "repo": "https://github.com/awslabs/dgl-lifesci",
        "license": "APACHE",
        "package": "dgllife",
        "available": _DGL_LIFESCI_AVAILABLE,
        "load_error": _DGL_LIFESCI_IMPORT_ERROR,
        "capabilities": [
            "is_dgl_lifesci_available",
            "dgl_lifesci_memory_add",
            "dgl_lifesci_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_dgl_lifesci_available",
    "dgl_lifesci_memory_add",
    "dgl_lifesci_memory_search",
    "dgl_lifesci_get_info",
]

if _DGL_LIFESCI_AVAILABLE:
    _logger.info("DGL-LifeSci integration loaded")
else:
    _logger.debug("DGL-LifeSci not available - no-op bridge")
