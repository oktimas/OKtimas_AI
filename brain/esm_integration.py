"""ESM integration for OKTIMAS.

Protein language models.
https://github.com/facebookresearch/esm

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ESM_AVAILABLE = False
_ESM_IMPORT_ERROR = None
try:
    import esm  # type: ignore
    _ESM_AVAILABLE = True
    _ESM_IMPORT_ERROR = None
except Exception as exc:
    _ESM_AVAILABLE = False
    _ESM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.esm")
_ENV_REQUIRED = ()


def is_esm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ESM_AVAILABLE


def esm_memory_add(text: str, namespace: str = "esm") -> str:
    """Store a note in the OKTIMAS memory layer under the ESM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def esm_memory_search(query: str, namespace: str = "esm", k: int = 3) -> list:
    """Search OKTIMAS memory for ESM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def esm_get_info() -> dict:
    """Return ESM integration info for discovery/registry."""
    info = {
        "name": "ESM",
        "repo": "https://github.com/facebookresearch/esm",
        "license": "MIT",
        "package": "fair-esm",
        "available": _ESM_AVAILABLE,
        "load_error": _ESM_IMPORT_ERROR,
        "capabilities": [
            "is_esm_available",
            "esm_memory_add",
            "esm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_esm_available",
    "esm_memory_add",
    "esm_memory_search",
    "esm_get_info",
]

if _ESM_AVAILABLE:
    _logger.info("ESM integration loaded")
else:
    _logger.debug("ESM not available - no-op bridge")
