"""AgentVerse integration for OKTIMAS.

AgentVerse (Apache-2.0) [B5] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openbmb/agentverse

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTVERSE_DIR',)
_AGENTVERSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTVERSE_ENDPOINT = _val
        break
_AGENTVERSE_AVAILABLE = bool(_AGENTVERSE_ENDPOINT)
_AGENTVERSE_IMPORT_ERROR = None if _AGENTVERSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentVerse adapter"
)


_logger = logging.getLogger("oktimas.agentverse")


def is_agentverse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTVERSE_AVAILABLE


def agentverse_memory_add(text: str, namespace: str = "agentverse") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentVerse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentverse_memory_search(query: str, namespace: str = "agentverse", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentVerse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentverse_get_info() -> dict:
    """Return AgentVerse integration info for discovery/registry."""
    return {
        "name": "AgentVerse",
        "repo": "https://github.com/openbmb/agentverse",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTVERSE_AVAILABLE,
        "load_error": _AGENTVERSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentverse_available",
            "agentverse_memory_add",
            "agentverse_memory_search",
        ],
    }


__all__ = [
    "is_agentverse_available",
    "agentverse_memory_add",
    "agentverse_memory_search",
    "agentverse_get_info",
]

if _AGENTVERSE_AVAILABLE:
    _logger.info("AgentVerse adapter configured")
else:
    _logger.debug("AgentVerse adapter not configured")
