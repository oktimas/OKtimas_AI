"""FinNLP integration for OKTIMAS.

FinNLP (MIT) [601] — optional Python package bridge with OKTIMAS memory.
https://github.com/AI4Finance-Foundation/FinNLP

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FINNLP_AVAILABLE = False
_FINNLP_IMPORT_ERROR = None
try:
    import finnlp  # type: ignore
    _FINNLP_AVAILABLE = True
    _FINNLP_IMPORT_ERROR = None
except BaseException as exc:
    _FINNLP_AVAILABLE = False
    _FINNLP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.finnlp")
_ENV_REQUIRED = ()


def is_finnlp_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FINNLP_AVAILABLE


def finnlp_memory_add(text: str, namespace: str = "finnlp") -> str:
    """Store a note in the OKTIMAS memory layer under the FinNLP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def finnlp_memory_search(query: str, namespace: str = "finnlp", k: int = 3) -> list:
    """Search OKTIMAS memory for FinNLP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def finnlp_get_info() -> dict:
    """Return FinNLP integration info for discovery/registry."""
    info = {
        "name": "FinNLP",
        "repo": "https://github.com/AI4Finance-Foundation/FinNLP",
        "license": "MIT",
        "package": "FinNLP",
        "available": _FINNLP_AVAILABLE,
        "load_error": _FINNLP_IMPORT_ERROR,
        "capabilities": [
            "is_finnlp_available",
            "finnlp_memory_add",
            "finnlp_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_finnlp_available",
    "finnlp_memory_add",
    "finnlp_memory_search",
    "finnlp_get_info",
]

if _FINNLP_AVAILABLE:
    _logger.info("FinNLP integration loaded")
else:
    _logger.debug("FinNLP not available - no-op bridge")
