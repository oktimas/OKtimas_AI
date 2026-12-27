"""Surya integration for OKTIMAS.

OCR, layout and reading-order models.
https://github.com/VikParuchuri/surya

License: GPL-3.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SURYA_AVAILABLE = False
_SURYA_IMPORT_ERROR = None
try:
    import surya  # type: ignore
    _SURYA_AVAILABLE = True
    _SURYA_IMPORT_ERROR = None
except Exception as exc:
    _SURYA_AVAILABLE = False
    _SURYA_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.surya")
_ENV_REQUIRED = ()


def is_surya_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SURYA_AVAILABLE


def surya_memory_add(text: str, namespace: str = "surya") -> str:
    """Store a note in the OKTIMAS memory layer under the Surya namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def surya_memory_search(query: str, namespace: str = "surya", k: int = 3) -> list:
    """Search OKTIMAS memory for Surya notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def surya_get_info() -> dict:
    """Return Surya integration info for discovery/registry."""
    info = {
        "name": "Surya",
        "repo": "https://github.com/VikParuchuri/surya",
        "license": "GPL-3.0",
        "package": "surya-ocr",
        "available": _SURYA_AVAILABLE,
        "load_error": _SURYA_IMPORT_ERROR,
        "capabilities": [
            "is_surya_available",
            "surya_memory_add",
            "surya_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_surya_available",
    "surya_memory_add",
    "surya_memory_search",
    "surya_get_info",
]

if _SURYA_AVAILABLE:
    _logger.info("Surya integration loaded")
else:
    _logger.debug("Surya not available - no-op bridge")
