"""LightEval integration for OKTIMAS.

LightEval (Apache-2.0) [B186] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/lighteval

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LIGHTEVAL_AVAILABLE = False
_LIGHTEVAL_IMPORT_ERROR = None
try:
    import lighteval  # type: ignore
    _LIGHTEVAL_AVAILABLE = True
    _LIGHTEVAL_IMPORT_ERROR = None
except Exception as exc:
    _LIGHTEVAL_AVAILABLE = False
    _LIGHTEVAL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.lighteval")
_ENV_REQUIRED = ()


def is_lighteval_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LIGHTEVAL_AVAILABLE


def lighteval_memory_add(text: str, namespace: str = "lighteval") -> str:
    """Store a note in the OKTIMAS memory layer under the LightEval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lighteval_memory_search(query: str, namespace: str = "lighteval", k: int = 3) -> list:
    """Search OKTIMAS memory for LightEval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lighteval_get_info() -> dict:
    """Return LightEval integration info for discovery/registry."""
    info = {
        "name": "LightEval",
        "repo": "https://github.com/huggingface/lighteval",
        "license": "Apache-2.0",
        "package": "lighteval",
        "available": _LIGHTEVAL_AVAILABLE,
        "load_error": _LIGHTEVAL_IMPORT_ERROR,
        "capabilities": [
            "is_lighteval_available",
            "lighteval_memory_add",
            "lighteval_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_lighteval_available",
    "lighteval_memory_add",
    "lighteval_memory_search",
    "lighteval_get_info",
]

if _LIGHTEVAL_AVAILABLE:
    _logger.info("LightEval integration loaded")
else:
    _logger.debug("LightEval not available - no-op bridge")
