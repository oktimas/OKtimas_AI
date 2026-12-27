"""Llama Stack integration for OKTIMAS.

Llama Stack (MIT) [B148] — optional Python package bridge with OKTIMAS memory.
https://github.com/meta-llama/llama-stack

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLAMA_STACK_AVAILABLE = False
_LLAMA_STACK_IMPORT_ERROR = None
try:
    import llama_stack  # type: ignore
    _LLAMA_STACK_AVAILABLE = True
    _LLAMA_STACK_IMPORT_ERROR = None
except Exception as exc:
    _LLAMA_STACK_AVAILABLE = False
    _LLAMA_STACK_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llama_stack")
_ENV_REQUIRED = ()


def is_llama_stack_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLAMA_STACK_AVAILABLE


def llama_stack_memory_add(text: str, namespace: str = "llama_stack") -> str:
    """Store a note in the OKTIMAS memory layer under the Llama Stack namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llama_stack_memory_search(query: str, namespace: str = "llama_stack", k: int = 3) -> list:
    """Search OKTIMAS memory for Llama Stack notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llama_stack_get_info() -> dict:
    """Return Llama Stack integration info for discovery/registry."""
    info = {
        "name": "Llama Stack",
        "repo": "https://github.com/meta-llama/llama-stack",
        "license": "MIT",
        "package": "llama-stack",
        "available": _LLAMA_STACK_AVAILABLE,
        "load_error": _LLAMA_STACK_IMPORT_ERROR,
        "capabilities": [
            "is_llama_stack_available",
            "llama_stack_memory_add",
            "llama_stack_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llama_stack_available",
    "llama_stack_memory_add",
    "llama_stack_memory_search",
    "llama_stack_get_info",
]

if _LLAMA_STACK_AVAILABLE:
    _logger.info("Llama Stack integration loaded")
else:
    _logger.debug("Llama Stack not available - no-op bridge")
