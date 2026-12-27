"""agents integration for OKTIMAS.

agents (Apache-2.0) [5] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiwaves-cn/agents

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTS_H_URL',)
_AGENTS_H_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTS_H_ENDPOINT = _val
        break
_AGENTS_H_AVAILABLE = bool(_AGENTS_H_ENDPOINT)
_AGENTS_H_IMPORT_ERROR = None if _AGENTS_H_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agents adapter"
)


_logger = logging.getLogger("oktimas.agents_h")


def is_agents_h_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTS_H_AVAILABLE


def agents_h_memory_add(text: str, namespace: str = "agents_h") -> str:
    """Store a note in the OKTIMAS memory layer under the agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_h_memory_search(query: str, namespace: str = "agents_h", k: int = 3) -> list:
    """Search OKTIMAS memory for agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_h_get_info() -> dict:
    """Return agents integration info for discovery/registry."""
    return {
        "name": "agents",
        "repo": "https://github.com/aiwaves-cn/agents",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTS_H_AVAILABLE,
        "load_error": _AGENTS_H_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agents_h_available",
            "agents_h_memory_add",
            "agents_h_memory_search",
        ],
    }


__all__ = [
    "is_agents_h_available",
    "agents_h_memory_add",
    "agents_h_memory_search",
    "agents_h_get_info",
]

if _AGENTS_H_AVAILABLE:
    _logger.info("agents adapter configured")
else:
    _logger.debug("agents adapter not configured")
