"""PraisonAI integration for OKTIMAS.

PraisonAI (MIT) [41] — optional Python package bridge with OKTIMAS memory.
https://github.com/MervinPraison/PraisonAI

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PRAISONAI_AVAILABLE = False
_PRAISONAI_IMPORT_ERROR = None
try:
    import praisonai  # type: ignore
    _PRAISONAI_AVAILABLE = True
    _PRAISONAI_IMPORT_ERROR = None
except BaseException as exc:
    _PRAISONAI_AVAILABLE = False
    _PRAISONAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.praisonai")
_ENV_REQUIRED = ('PRAISONAI_URL',)


def is_praisonai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PRAISONAI_AVAILABLE


def praisonai_memory_add(text: str, namespace: str = "praisonai") -> str:
    """Store a note in the OKTIMAS memory layer under the PraisonAI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def praisonai_memory_search(query: str, namespace: str = "praisonai", k: int = 3) -> list:
    """Search OKTIMAS memory for PraisonAI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def praisonai_get_info() -> dict:
    """Return PraisonAI integration info for discovery/registry."""
    info = {
        "name": "PraisonAI",
        "repo": "https://github.com/MervinPraison/PraisonAI",
        "license": "MIT",
        "package": "PraisonAI",
        "available": _PRAISONAI_AVAILABLE,
        "load_error": _PRAISONAI_IMPORT_ERROR,
        "capabilities": [
            "is_praisonai_available",
            "praisonai_memory_add",
            "praisonai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_praisonai_available",
    "praisonai_memory_add",
    "praisonai_memory_search",
    "praisonai_get_info",
]

if _PRAISONAI_AVAILABLE:
    _logger.info("PraisonAI integration loaded")
else:
    _logger.debug("PraisonAI not available - no-op bridge")
