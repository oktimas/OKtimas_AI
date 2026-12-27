"""any-llm integration for OKTIMAS.

any-llm (Apache-2.0) [B46] — optional Python package bridge with OKTIMAS memory.
https://github.com/mozilla-ai/any-llm

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ANY_LLM_AVAILABLE = False
_ANY_LLM_IMPORT_ERROR = None
try:
    import any_llm  # type: ignore
    _ANY_LLM_AVAILABLE = True
    _ANY_LLM_IMPORT_ERROR = None
except Exception as exc:
    _ANY_LLM_AVAILABLE = False
    _ANY_LLM_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.any_llm")
_ENV_REQUIRED = ()


def is_any_llm_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ANY_LLM_AVAILABLE


def any_llm_memory_add(text: str, namespace: str = "any_llm") -> str:
    """Store a note in the OKTIMAS memory layer under the any-llm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def any_llm_memory_search(query: str, namespace: str = "any_llm", k: int = 3) -> list:
    """Search OKTIMAS memory for any-llm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def any_llm_get_info() -> dict:
    """Return any-llm integration info for discovery/registry."""
    info = {
        "name": "any-llm",
        "repo": "https://github.com/mozilla-ai/any-llm",
        "license": "Apache-2.0",
        "package": "any-llm-sdk",
        "available": _ANY_LLM_AVAILABLE,
        "load_error": _ANY_LLM_IMPORT_ERROR,
        "capabilities": [
            "is_any_llm_available",
            "any_llm_memory_add",
            "any_llm_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_any_llm_available",
    "any_llm_memory_add",
    "any_llm_memory_search",
    "any_llm_get_info",
]

if _ANY_LLM_AVAILABLE:
    _logger.info("any-llm integration loaded")
else:
    _logger.debug("any-llm not available - no-op bridge")
