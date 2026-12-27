"""llm-sandbox integration for OKTIMAS.

llm-sandbox (unverified) [376] — optional Python package bridge with OKTIMAS memory.
https://github.com/vndee/llm-sandbox

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLM_SANDBOX_AVAILABLE = False
_LLM_SANDBOX_IMPORT_ERROR = None
try:
    import llm_sandbox  # type: ignore
    _LLM_SANDBOX_AVAILABLE = True
    _LLM_SANDBOX_IMPORT_ERROR = None
except BaseException as exc:
    _LLM_SANDBOX_AVAILABLE = False
    _LLM_SANDBOX_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llm_sandbox")
_ENV_REQUIRED = ('LLM_SANDBOX_URL',)


def is_llm_sandbox_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLM_SANDBOX_AVAILABLE


def llm_sandbox_memory_add(text: str, namespace: str = "llm_sandbox") -> str:
    """Store a note in the OKTIMAS memory layer under the llm-sandbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_sandbox_memory_search(query: str, namespace: str = "llm_sandbox", k: int = 3) -> list:
    """Search OKTIMAS memory for llm-sandbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_sandbox_get_info() -> dict:
    """Return llm-sandbox integration info for discovery/registry."""
    info = {
        "name": "llm-sandbox",
        "repo": "https://github.com/vndee/llm-sandbox",
        "license": "unverified",
        "package": "llm-sandbox",
        "available": _LLM_SANDBOX_AVAILABLE,
        "load_error": _LLM_SANDBOX_IMPORT_ERROR,
        "capabilities": [
            "is_llm_sandbox_available",
            "llm_sandbox_memory_add",
            "llm_sandbox_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llm_sandbox_available",
    "llm_sandbox_memory_add",
    "llm_sandbox_memory_search",
    "llm_sandbox_get_info",
]

if _LLM_SANDBOX_AVAILABLE:
    _logger.info("llm-sandbox integration loaded")
else:
    _logger.debug("llm-sandbox not available - no-op bridge")
