"""AgentGuide integration for OKTIMAS.

AgentGuide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/adongwanai/agentguide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTGUIDE_URL',)
_AGENTGUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTGUIDE_ENDPOINT = _val
        break
_AGENTGUIDE_AVAILABLE = bool(_AGENTGUIDE_ENDPOINT)
_AGENTGUIDE_IMPORT_ERROR = None if _AGENTGUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentGuide adapter"
)


_logger = logging.getLogger("oktimas.agentguide")


def is_agentguide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTGUIDE_AVAILABLE


def agentguide_memory_add(text: str, namespace: str = "agentguide") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentGuide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentguide_memory_search(query: str, namespace: str = "agentguide", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentGuide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentguide_get_info() -> dict:
    """Return AgentGuide integration info for discovery/registry."""
    return {
        "name": "AgentGuide",
        "repo": "https://github.com/adongwanai/agentguide",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTGUIDE_AVAILABLE,
        "load_error": _AGENTGUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentguide_available",
            "agentguide_memory_add",
            "agentguide_memory_search",
        ],
    }


__all__ = [
    "is_agentguide_available",
    "agentguide_memory_add",
    "agentguide_memory_search",
    "agentguide_get_info",
]

if _AGENTGUIDE_AVAILABLE:
    _logger.info("AgentGuide adapter configured")
else:
    _logger.debug("AgentGuide adapter not configured")
