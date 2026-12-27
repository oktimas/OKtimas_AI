"""FinRL-Meta integration for OKTIMAS.

FinRL-Meta (MIT) [600] — optional Python package bridge with OKTIMAS memory.
https://github.com/AI4Finance-Foundation/FinRL-Meta

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_FINRL_META_AVAILABLE = False
_FINRL_META_IMPORT_ERROR = None
try:
    import finrl_meta  # type: ignore
    _FINRL_META_AVAILABLE = True
    _FINRL_META_IMPORT_ERROR = None
except BaseException as exc:
    _FINRL_META_AVAILABLE = False
    _FINRL_META_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.finrl_meta")
_ENV_REQUIRED = ()


def is_finrl_meta_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _FINRL_META_AVAILABLE


def finrl_meta_memory_add(text: str, namespace: str = "finrl_meta") -> str:
    """Store a note in the OKTIMAS memory layer under the FinRL-Meta namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def finrl_meta_memory_search(query: str, namespace: str = "finrl_meta", k: int = 3) -> list:
    """Search OKTIMAS memory for FinRL-Meta notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def finrl_meta_get_info() -> dict:
    """Return FinRL-Meta integration info for discovery/registry."""
    info = {
        "name": "FinRL-Meta",
        "repo": "https://github.com/AI4Finance-Foundation/FinRL-Meta",
        "license": "MIT",
        "package": "finrl-meta",
        "available": _FINRL_META_AVAILABLE,
        "load_error": _FINRL_META_IMPORT_ERROR,
        "capabilities": [
            "is_finrl_meta_available",
            "finrl_meta_memory_add",
            "finrl_meta_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_finrl_meta_available",
    "finrl_meta_memory_add",
    "finrl_meta_memory_search",
    "finrl_meta_get_info",
]

if _FINRL_META_AVAILABLE:
    _logger.info("FinRL-Meta integration loaded")
else:
    _logger.debug("FinRL-Meta not available - no-op bridge")
