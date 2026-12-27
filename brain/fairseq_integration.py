"""facebookresearch/fairseq integration for OKTIMAS.

facebookresearch/fairseq (MIT License) [1108] — optional Python package bridge with OKTIMAS memory.
https://github.com/facebookresearch/fairseq

License: MIT License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FAIRSEQ_AVAILABLE = False
_FAIRSEQ_IMPORT_ERROR = None
try:
    import fairseq  # type: ignore
    _FAIRSEQ_AVAILABLE = True
    _FAIRSEQ_IMPORT_ERROR = None
except BaseException as exc:
    _FAIRSEQ_AVAILABLE = False
    _FAIRSEQ_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.fairseq")
_ENV_REQUIRED = ()


def is_fairseq_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FAIRSEQ_AVAILABLE


def fairseq_memory_add(text: str, namespace: str = "fairseq") -> str:
    """Store a note in the OKTIMAS memory layer under the facebookresearch/fairseq namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fairseq_memory_search(query: str, namespace: str = "fairseq", k: int = 3) -> list:
    """Search OKTIMAS memory for facebookresearch/fairseq notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fairseq_get_info() -> dict:
    """Return facebookresearch/fairseq integration info for discovery/registry."""
    info = {
        "name": "facebookresearch/fairseq",
        "repo": "https://github.com/facebookresearch/fairseq",
        "license": "MIT License",
        "package": "fairseq",
        "available": _FAIRSEQ_AVAILABLE,
        "load_error": _FAIRSEQ_IMPORT_ERROR,
        "capabilities": [
            "is_fairseq_available",
            "fairseq_memory_add",
            "fairseq_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_fairseq_available",
    "fairseq_memory_add",
    "fairseq_memory_search",
    "fairseq_get_info",
]

if _FAIRSEQ_AVAILABLE:
    _logger.info("facebookresearch/fairseq integration loaded")
else:
    _logger.debug("facebookresearch/fairseq not available - no-op bridge")
