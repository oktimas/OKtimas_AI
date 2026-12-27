"""LLM Guard integration for OKTIMAS.

LLM Guard (unverified) [1187] — optional Python package bridge with OKTIMAS memory.
https://github.com/protectai/llm-guard

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLM_GUARD_AVAILABLE = False
_LLM_GUARD_IMPORT_ERROR = None
try:
    import llm_guard  # type: ignore
    _LLM_GUARD_AVAILABLE = True
    _LLM_GUARD_IMPORT_ERROR = None
except BaseException as exc:
    _LLM_GUARD_AVAILABLE = False
    _LLM_GUARD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llm_guard")
_ENV_REQUIRED = ()


def is_llm_guard_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLM_GUARD_AVAILABLE


def llm_guard_memory_add(text: str, namespace: str = "llm_guard") -> str:
    """Store a note in the OKTIMAS memory layer under the LLM Guard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_guard_memory_search(query: str, namespace: str = "llm_guard", k: int = 3) -> list:
    """Search OKTIMAS memory for LLM Guard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_guard_get_info() -> dict:
    """Return LLM Guard integration info for discovery/registry."""
    info = {
        "name": "LLM Guard",
        "repo": "https://github.com/protectai/llm-guard",
        "license": "unverified",
        "package": "llm-guard",
        "available": _LLM_GUARD_AVAILABLE,
        "load_error": _LLM_GUARD_IMPORT_ERROR,
        "capabilities": [
            "is_llm_guard_available",
            "llm_guard_memory_add",
            "llm_guard_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llm_guard_available",
    "llm_guard_memory_add",
    "llm_guard_memory_search",
    "llm_guard_get_info",
]

if _LLM_GUARD_AVAILABLE:
    _logger.info("LLM Guard integration loaded")
else:
    _logger.debug("LLM Guard not available - no-op bridge")
