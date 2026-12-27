"""Captum integration for OKTIMAS.

Captum (BSD-3-Clause) [B228] — optional Python package bridge with OKTIMAS memory.
https://github.com/pytorch/captum

License: BSD-3-Clause. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_CAPTUM_AVAILABLE = False
_CAPTUM_IMPORT_ERROR = None
try:
    import captum  # type: ignore
    _CAPTUM_AVAILABLE = True
    _CAPTUM_IMPORT_ERROR = None
except Exception as exc:
    _CAPTUM_AVAILABLE = False
    _CAPTUM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.captum")
_ENV_REQUIRED = ()


def is_captum_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _CAPTUM_AVAILABLE


def captum_memory_add(text: str, namespace: str = "captum") -> str:
    """Store a note in the OKTIMAS memory layer under the Captum namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def captum_memory_search(query: str, namespace: str = "captum", k: int = 3) -> list:
    """Search OKTIMAS memory for Captum notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def captum_get_info() -> dict:
    """Return Captum integration info for discovery/registry."""
    info = {
        "name": "Captum",
        "repo": "https://github.com/pytorch/captum",
        "license": "BSD-3-Clause",
        "package": "captum",
        "available": _CAPTUM_AVAILABLE,
        "load_error": _CAPTUM_IMPORT_ERROR,
        "capabilities": [
            "is_captum_available",
            "captum_memory_add",
            "captum_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_captum_available",
    "captum_memory_add",
    "captum_memory_search",
    "captum_get_info",
]

if _CAPTUM_AVAILABLE:
    _logger.info("Captum integration loaded")
else:
    _logger.debug("Captum not available - no-op bridge")
