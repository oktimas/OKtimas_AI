"""MONAI integration for OKTIMAS.

Medical imaging deep learning toolkit.
https://github.com/Project-MONAI/MONAI

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MONAI_AVAILABLE = False
_MONAI_IMPORT_ERROR = None
try:
    import monai  # type: ignore
    _MONAI_AVAILABLE = True
    _MONAI_IMPORT_ERROR = None
except Exception as exc:
    _MONAI_AVAILABLE = False
    _MONAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.monai")
_ENV_REQUIRED = ()


def is_monai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MONAI_AVAILABLE


def monai_memory_add(text: str, namespace: str = "monai") -> str:
    """Store a note in the OKTIMAS memory layer under the MONAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def monai_memory_search(query: str, namespace: str = "monai", k: int = 3) -> list:
    """Search OKTIMAS memory for MONAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def monai_get_info() -> dict:
    """Return MONAI integration info for discovery/registry."""
    info = {
        "name": "MONAI",
        "repo": "https://github.com/Project-MONAI/MONAI",
        "license": "Apache-2.0",
        "package": "monai",
        "available": _MONAI_AVAILABLE,
        "load_error": _MONAI_IMPORT_ERROR,
        "capabilities": [
            "is_monai_available",
            "monai_memory_add",
            "monai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_monai_available",
    "monai_memory_add",
    "monai_memory_search",
    "monai_get_info",
]

if _MONAI_AVAILABLE:
    _logger.info("MONAI integration loaded")
else:
    _logger.debug("MONAI not available - no-op bridge")
