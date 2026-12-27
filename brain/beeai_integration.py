"""BeeAI Framework integration for OKTIMAS.

BeeAI Framework (Apache-2.0) [B29] — optional Python package bridge with OKTIMAS memory.
https://github.com/i-am-bee/beeai-framework

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BEEAI_AVAILABLE = False
_BEEAI_IMPORT_ERROR = None
try:
    import beeai_framework  # type: ignore
    _BEEAI_AVAILABLE = True
    _BEEAI_IMPORT_ERROR = None
except Exception as exc:
    _BEEAI_AVAILABLE = False
    _BEEAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.beeai")
_ENV_REQUIRED = ()


def is_beeai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BEEAI_AVAILABLE


def beeai_memory_add(text: str, namespace: str = "beeai") -> str:
    """Store a note in the OKTIMAS memory layer under the BeeAI Framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beeai_memory_search(query: str, namespace: str = "beeai", k: int = 3) -> list:
    """Search OKTIMAS memory for BeeAI Framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def beeai_get_info() -> dict:
    """Return BeeAI Framework integration info for discovery/registry."""
    info = {
        "name": "BeeAI Framework",
        "repo": "https://github.com/i-am-bee/beeai-framework",
        "license": "Apache-2.0",
        "package": "beeai-framework",
        "available": _BEEAI_AVAILABLE,
        "load_error": _BEEAI_IMPORT_ERROR,
        "capabilities": [
            "is_beeai_available",
            "beeai_memory_add",
            "beeai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_beeai_available",
    "beeai_memory_add",
    "beeai_memory_search",
    "beeai_get_info",
]

if _BEEAI_AVAILABLE:
    _logger.info("BeeAI Framework integration loaded")
else:
    _logger.debug("BeeAI Framework not available - no-op bridge")
