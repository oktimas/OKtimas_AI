"""run-llama/llama_index integration for OKTIMAS.

run-llama/llama_index (unverified) [1122] — optional Python package bridge with OKTIMAS memory.
https://github.com/run-llama/llama_index

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLAMA_INDEX_AVAILABLE = False
_LLAMA_INDEX_IMPORT_ERROR = None
try:
    import llama_index  # type: ignore
    _LLAMA_INDEX_AVAILABLE = True
    _LLAMA_INDEX_IMPORT_ERROR = None
except BaseException as exc:
    _LLAMA_INDEX_AVAILABLE = False
    _LLAMA_INDEX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llama_index")
_ENV_REQUIRED = ()


def is_llama_index_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLAMA_INDEX_AVAILABLE


def llama_index_memory_add(text: str, namespace: str = "llama_index") -> str:
    """Store a note in the OKTIMAS memory layer under the run-llama/llama_index namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_index_memory_search(query: str, namespace: str = "llama_index", k: int = 3) -> list:
    """Search OKTIMAS memory for run-llama/llama_index notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_index_get_info() -> dict:
    """Return run-llama/llama_index integration info for discovery/registry."""
    info = {
        "name": "run-llama/llama_index",
        "repo": "https://github.com/run-llama/llama_index",
        "license": "unverified",
        "package": "llama-index",
        "available": _LLAMA_INDEX_AVAILABLE,
        "load_error": _LLAMA_INDEX_IMPORT_ERROR,
        "capabilities": [
            "is_llama_index_available",
            "llama_index_memory_add",
            "llama_index_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llama_index_available",
    "llama_index_memory_add",
    "llama_index_memory_search",
    "llama_index_get_info",
]

if _LLAMA_INDEX_AVAILABLE:
    _logger.info("run-llama/llama_index integration loaded")
else:
    _logger.debug("run-llama/llama_index not available - no-op bridge")
