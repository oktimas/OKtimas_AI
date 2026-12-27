"""Agent Squad integration for OKTIMAS.

Agent Squad (Apache-2.0) [B37] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/awslabs/agent-squad

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SQUAD_DIR',)
_AGENT_SQUAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SQUAD_ENDPOINT = _val
        break
_AGENT_SQUAD_AVAILABLE = bool(_AGENT_SQUAD_ENDPOINT)
_AGENT_SQUAD_IMPORT_ERROR = None if _AGENT_SQUAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent Squad adapter"
)


_logger = logging.getLogger("oktimas.agent_squad")


def is_agent_squad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SQUAD_AVAILABLE


def agent_squad_memory_add(text: str, namespace: str = "agent_squad") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent Squad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_squad_memory_search(query: str, namespace: str = "agent_squad", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent Squad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_squad_get_info() -> dict:
    """Return Agent Squad integration info for discovery/registry."""
    return {
        "name": "Agent Squad",
        "repo": "https://github.com/awslabs/agent-squad",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENT_SQUAD_AVAILABLE,
        "load_error": _AGENT_SQUAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_squad_available",
            "agent_squad_memory_add",
            "agent_squad_memory_search",
        ],
    }


__all__ = [
    "is_agent_squad_available",
    "agent_squad_memory_add",
    "agent_squad_memory_search",
    "agent_squad_get_info",
]

if _AGENT_SQUAD_AVAILABLE:
    _logger.info("Agent Squad adapter configured")
else:
    _logger.debug("Agent Squad adapter not configured")
