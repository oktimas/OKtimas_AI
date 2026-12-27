"""agent-sandbox integration for OKTIMAS.

agent-sandbox (Apache-2.0) [82] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kubernetes-sigs/agent-sandbox

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_SANDBOX_URL',)
_AGENT_SANDBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_SANDBOX_ENDPOINT = _val
        break
_AGENT_SANDBOX_AVAILABLE = bool(_AGENT_SANDBOX_ENDPOINT)
_AGENT_SANDBOX_IMPORT_ERROR = None if _AGENT_SANDBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-sandbox adapter"
)


_logger = logging.getLogger("oktimas.agent_sandbox")


def is_agent_sandbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_SANDBOX_AVAILABLE


def agent_sandbox_memory_add(text: str, namespace: str = "agent_sandbox") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-sandbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_sandbox_memory_search(query: str, namespace: str = "agent_sandbox", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-sandbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_sandbox_get_info() -> dict:
    """Return agent-sandbox integration info for discovery/registry."""
    return {
        "name": "agent-sandbox",
        "repo": "https://github.com/kubernetes-sigs/agent-sandbox",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENT_SANDBOX_AVAILABLE,
        "load_error": _AGENT_SANDBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_sandbox_available",
            "agent_sandbox_memory_add",
            "agent_sandbox_memory_search",
        ],
    }


__all__ = [
    "is_agent_sandbox_available",
    "agent_sandbox_memory_add",
    "agent_sandbox_memory_search",
    "agent_sandbox_get_info",
]

if _AGENT_SANDBOX_AVAILABLE:
    _logger.info("agent-sandbox adapter configured")
else:
    _logger.debug("agent-sandbox adapter not configured")
