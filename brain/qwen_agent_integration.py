"""Qwen-Agent integration for OKTIMAS.

Qwen-Agent (Apache-2.0) [B8] — optional Python package bridge with OKTIMAS memory.
https://github.com/QwenLM/Qwen-Agent

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_QWEN_AGENT_AVAILABLE = False
_QWEN_AGENT_IMPORT_ERROR = None
try:
    import qwen_agent  # type: ignore
    _QWEN_AGENT_AVAILABLE = True
    _QWEN_AGENT_IMPORT_ERROR = None
except Exception as exc:
    _QWEN_AGENT_AVAILABLE = False
    _QWEN_AGENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.qwen_agent")
_ENV_REQUIRED = ()


def is_qwen_agent_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _QWEN_AGENT_AVAILABLE


def qwen_agent_memory_add(text: str, namespace: str = "qwen_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Qwen-Agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwen_agent_memory_search(query: str, namespace: str = "qwen_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Qwen-Agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwen_agent_get_info() -> dict:
    """Return Qwen-Agent integration info for discovery/registry."""
    info = {
        "name": "Qwen-Agent",
        "repo": "https://github.com/QwenLM/Qwen-Agent",
        "license": "Apache-2.0",
        "package": "qwen-agent",
        "available": _QWEN_AGENT_AVAILABLE,
        "load_error": _QWEN_AGENT_IMPORT_ERROR,
        "capabilities": [
            "is_qwen_agent_available",
            "qwen_agent_memory_add",
            "qwen_agent_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_qwen_agent_available",
    "qwen_agent_memory_add",
    "qwen_agent_memory_search",
    "qwen_agent_get_info",
]

if _QWEN_AGENT_AVAILABLE:
    _logger.info("Qwen-Agent integration loaded")
else:
    _logger.debug("Qwen-Agent not available - no-op bridge")
