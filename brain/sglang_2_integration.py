"""SGLang integration for OKTIMAS.

SGLang (Apache Software License) [1206] — optional Python package bridge with OKTIMAS memory.
https://github.com/sgl-project/sglang

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SGLANG_2_AVAILABLE = False
_SGLANG_2_IMPORT_ERROR = None
try:
    import sglang  # type: ignore
    _SGLANG_2_AVAILABLE = True
    _SGLANG_2_IMPORT_ERROR = None
except BaseException as exc:
    _SGLANG_2_AVAILABLE = False
    _SGLANG_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.sglang_2")
_ENV_REQUIRED = ()


def is_sglang_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SGLANG_2_AVAILABLE


def sglang_2_memory_add(text: str, namespace: str = "sglang_2") -> str:
    """Store a note in the OKTIMAS memory layer under the SGLang namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sglang_2_memory_search(query: str, namespace: str = "sglang_2", k: int = 3) -> list:
    """Search OKTIMAS memory for SGLang notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sglang_2_get_info() -> dict:
    """Return SGLang integration info for discovery/registry."""
    info = {
        "name": "SGLang",
        "repo": "https://github.com/sgl-project/sglang",
        "license": "Apache Software License",
        "package": "sglang",
        "available": _SGLANG_2_AVAILABLE,
        "load_error": _SGLANG_2_IMPORT_ERROR,
        "capabilities": [
            "is_sglang_2_available",
            "sglang_2_memory_add",
            "sglang_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_sglang_2_available",
    "sglang_2_memory_add",
    "sglang_2_memory_search",
    "sglang_2_get_info",
]

if _SGLANG_2_AVAILABLE:
    _logger.info("SGLang integration loaded")
else:
    _logger.debug("SGLang not available - no-op bridge")
