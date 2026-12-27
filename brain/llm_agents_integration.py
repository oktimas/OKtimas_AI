"""llm agents integration for OKTIMAS.

llm agents (MIT) [55] — optional Python package bridge with OKTIMAS memory.
https://github.com/mpaepper/llm_agents

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_LLM_AGENTS_AVAILABLE = False
_LLM_AGENTS_IMPORT_ERROR = None
try:
    import llm_agents  # type: ignore
    _LLM_AGENTS_AVAILABLE = True
    _LLM_AGENTS_IMPORT_ERROR = None
except BaseException as exc:
    _LLM_AGENTS_AVAILABLE = False
    _LLM_AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.llm_agents")
_ENV_REQUIRED = ('LLM_AGENTS_URL',)


def is_llm_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _LLM_AGENTS_AVAILABLE


def llm_agents_memory_add(text: str, namespace: str = "llm_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the llm agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_agents_memory_search(query: str, namespace: str = "llm_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for llm agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_agents_get_info() -> dict:
    """Return llm agents integration info for discovery/registry."""
    info = {
        "name": "llm agents",
        "repo": "https://github.com/mpaepper/llm_agents",
        "license": "MIT",
        "package": "llm-agents",
        "available": _LLM_AGENTS_AVAILABLE,
        "load_error": _LLM_AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_llm_agents_available",
            "llm_agents_memory_add",
            "llm_agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_llm_agents_available",
    "llm_agents_memory_add",
    "llm_agents_memory_search",
    "llm_agents_get_info",
]

if _LLM_AGENTS_AVAILABLE:
    _logger.info("llm agents integration loaded")
else:
    _logger.debug("llm agents not available - no-op bridge")
