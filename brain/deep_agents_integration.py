"""Deep Agents integration for OKTIMAS.

Deep Agents (MIT) [325] — optional Python package bridge with OKTIMAS memory.
https://github.com/langchain-ai/deepagents

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_DEEP_AGENTS_AVAILABLE = False
_DEEP_AGENTS_IMPORT_ERROR = None
try:
    import deepagents  # type: ignore
    _DEEP_AGENTS_AVAILABLE = True
    _DEEP_AGENTS_IMPORT_ERROR = None
except BaseException as exc:
    _DEEP_AGENTS_AVAILABLE = False
    _DEEP_AGENTS_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.deep_agents")
_ENV_REQUIRED = ('DEEP_AGENTS_URL',)


def is_deep_agents_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _DEEP_AGENTS_AVAILABLE


def deep_agents_memory_add(text: str, namespace: str = "deep_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Deep Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deep_agents_memory_search(query: str, namespace: str = "deep_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Deep Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deep_agents_get_info() -> dict:
    """Return Deep Agents integration info for discovery/registry."""
    info = {
        "name": "Deep Agents",
        "repo": "https://github.com/langchain-ai/deepagents",
        "license": "MIT",
        "package": "deepagents",
        "available": _DEEP_AGENTS_AVAILABLE,
        "load_error": _DEEP_AGENTS_IMPORT_ERROR,
        "capabilities": [
            "is_deep_agents_available",
            "deep_agents_memory_add",
            "deep_agents_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_deep_agents_available",
    "deep_agents_memory_add",
    "deep_agents_memory_search",
    "deep_agents_get_info",
]

if _DEEP_AGENTS_AVAILABLE:
    _logger.info("Deep Agents integration loaded")
else:
    _logger.debug("Deep Agents not available - no-op bridge")
