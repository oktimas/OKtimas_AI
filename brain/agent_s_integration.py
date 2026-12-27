"""Agent-S integration for OKTIMAS.

Agent-S (Apache-2.0) [B1] — optional Python package bridge with OKTIMAS memory.
https://github.com/simular-ai/Agent-S

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_AGENT_S_AVAILABLE = False
_AGENT_S_IMPORT_ERROR = None
try:
    import gui_agents  # type: ignore
    _AGENT_S_AVAILABLE = True
    _AGENT_S_IMPORT_ERROR = None
except Exception as exc:
    _AGENT_S_AVAILABLE = False
    _AGENT_S_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.agent_s")
_ENV_REQUIRED = ()


def is_agent_s_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _AGENT_S_AVAILABLE


def agent_s_memory_add(text: str, namespace: str = "agent_s") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-S namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_s_memory_search(query: str, namespace: str = "agent_s", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-S notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_s_get_info() -> dict:
    """Return Agent-S integration info for discovery/registry."""
    info = {
        "name": "Agent-S",
        "repo": "https://github.com/simular-ai/Agent-S",
        "license": "Apache-2.0",
        "package": "gui-agents",
        "available": _AGENT_S_AVAILABLE,
        "load_error": _AGENT_S_IMPORT_ERROR,
        "capabilities": [
            "is_agent_s_available",
            "agent_s_memory_add",
            "agent_s_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_agent_s_available",
    "agent_s_memory_add",
    "agent_s_memory_search",
    "agent_s_get_info",
]

if _AGENT_S_AVAILABLE:
    _logger.info("Agent-S integration loaded")
else:
    _logger.debug("Agent-S not available - no-op bridge")
