"""llama-models integration for OKTIMAS.

llama-models (unverified) [111] — optional Python package bridge with OKTIMAS memory.
https://github.com/meta-llama/llama-models

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLAMA_MODELS_AVAILABLE = False
_LLAMA_MODELS_IMPORT_ERROR = None
try:
    import llama_models  # type: ignore
    _LLAMA_MODELS_AVAILABLE = True
    _LLAMA_MODELS_IMPORT_ERROR = None
except BaseException as exc:
    _LLAMA_MODELS_AVAILABLE = False
    _LLAMA_MODELS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llama_models")
_ENV_REQUIRED = ('LLAMA_MODELS_URL',)


def is_llama_models_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLAMA_MODELS_AVAILABLE


def llama_models_memory_add(text: str, namespace: str = "llama_models") -> str:
    """Store a note in the OKTIMAS memory layer under the llama-models namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_models_memory_search(query: str, namespace: str = "llama_models", k: int = 3) -> list:
    """Search OKTIMAS memory for llama-models notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_models_get_info() -> dict:
    """Return llama-models integration info for discovery/registry."""
    info = {
        "name": "llama-models",
        "repo": "https://github.com/meta-llama/llama-models",
        "license": "unverified",
        "package": "llama-models",
        "available": _LLAMA_MODELS_AVAILABLE,
        "load_error": _LLAMA_MODELS_IMPORT_ERROR,
        "capabilities": [
            "is_llama_models_available",
            "llama_models_memory_add",
            "llama_models_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llama_models_available",
    "llama_models_memory_add",
    "llama_models_memory_search",
    "llama_models_get_info",
]

if _LLAMA_MODELS_AVAILABLE:
    _logger.info("llama-models integration loaded")
else:
    _logger.debug("llama-models not available - no-op bridge")
