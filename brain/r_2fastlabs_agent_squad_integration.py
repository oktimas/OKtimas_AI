"""agent-squad integration for OKTIMAS.

agent-squad (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/2fastlabs/agent-squad

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('R_2FASTLABS_AGENT_SQUAD_URL',)
_R_2FASTLABS_AGENT_SQUAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _R_2FASTLABS_AGENT_SQUAD_ENDPOINT = _val
        break
_R_2FASTLABS_AGENT_SQUAD_AVAILABLE = bool(_R_2FASTLABS_AGENT_SQUAD_ENDPOINT)
_R_2FASTLABS_AGENT_SQUAD_IMPORT_ERROR = None if _R_2FASTLABS_AGENT_SQUAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-squad adapter"
)


_logger = logging.getLogger("oktimas.r_2fastlabs_agent_squad")


def is_r_2fastlabs_agent_squad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _R_2FASTLABS_AGENT_SQUAD_AVAILABLE


def r_2fastlabs_agent_squad_memory_add(text: str, namespace: str = "r_2fastlabs_agent_squad") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-squad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def r_2fastlabs_agent_squad_memory_search(query: str, namespace: str = "r_2fastlabs_agent_squad", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-squad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def r_2fastlabs_agent_squad_get_info() -> dict:
    """Return agent-squad integration info for discovery/registry."""
    return {
        "name": "agent-squad",
        "repo": "https://github.com/2fastlabs/agent-squad",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _R_2FASTLABS_AGENT_SQUAD_AVAILABLE,
        "load_error": _R_2FASTLABS_AGENT_SQUAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_r_2fastlabs_agent_squad_available",
            "r_2fastlabs_agent_squad_memory_add",
            "r_2fastlabs_agent_squad_memory_search",
        ],
    }


__all__ = [
    "is_r_2fastlabs_agent_squad_available",
    "r_2fastlabs_agent_squad_memory_add",
    "r_2fastlabs_agent_squad_memory_search",
    "r_2fastlabs_agent_squad_get_info",
]

if _R_2FASTLABS_AGENT_SQUAD_AVAILABLE:
    _logger.info("agent-squad adapter configured")
else:
    _logger.debug("agent-squad adapter not configured")
