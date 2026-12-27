"""TensorRT-LLM integration for OKTIMAS.

TensorRT-LLM (Apache-2.0) [339] — optional Python package bridge with OKTIMAS memory.
https://github.com/NVIDIA/TensorRT-LLM

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TENSORRT_LLM_AVAILABLE = False
_TENSORRT_LLM_IMPORT_ERROR = None
try:
    import tensorrt_llm  # type: ignore
    _TENSORRT_LLM_AVAILABLE = True
    _TENSORRT_LLM_IMPORT_ERROR = None
except Exception as exc:
    _TENSORRT_LLM_AVAILABLE = False
    _TENSORRT_LLM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.tensorrt_llm")
_ENV_REQUIRED = ()


def is_tensorrt_llm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TENSORRT_LLM_AVAILABLE


def tensorrt_llm_memory_add(text: str, namespace: str = "tensorrt_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the TensorRT-LLM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tensorrt_llm_memory_search(query: str, namespace: str = "tensorrt_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for TensorRT-LLM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tensorrt_llm_get_info() -> dict:
    """Return TensorRT-LLM integration info for discovery/registry."""
    info = {
        "name": "TensorRT-LLM",
        "repo": "https://github.com/NVIDIA/TensorRT-LLM",
        "license": "Apache-2.0",
        "package": "tensorrt-llm",
        "available": _TENSORRT_LLM_AVAILABLE,
        "load_error": _TENSORRT_LLM_IMPORT_ERROR,
        "capabilities": [
            "is_tensorrt_llm_available",
            "tensorrt_llm_memory_add",
            "tensorrt_llm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_tensorrt_llm_available",
    "tensorrt_llm_memory_add",
    "tensorrt_llm_memory_search",
    "tensorrt_llm_get_info",
]

if _TENSORRT_LLM_AVAILABLE:
    _logger.info("TensorRT-LLM integration loaded")
else:
    _logger.debug("TensorRT-LLM not available - no-op bridge")
