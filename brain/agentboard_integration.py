"""AgentBoard integration for OKTIMAS.

AgentBoard (Apache-2.0) [B199] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkust-nlp/AgentBoard

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTBOARD_DIR',)
_AGENTBOARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTBOARD_ENDPOINT = _val
        break
_AGENTBOARD_AVAILABLE = bool(_AGENTBOARD_ENDPOINT)
_AGENTBOARD_IMPORT_ERROR = None if _AGENTBOARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgentBoard adapter"
)


_logger = logging.getLogger("oktimas.agentboard")


def is_agentboard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTBOARD_AVAILABLE


def agentboard_memory_add(text: str, namespace: str = "agentboard") -> str:
    """Store a note in the OKTIMAS memory layer under the AgentBoard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentboard_memory_search(query: str, namespace: str = "agentboard", k: int = 3) -> list:
    """Search OKTIMAS memory for AgentBoard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentboard_get_info() -> dict:
    """Return AgentBoard integration info for discovery/registry."""
    return {
        "name": "AgentBoard",
        "repo": "https://github.com/hkust-nlp/AgentBoard",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTBOARD_AVAILABLE,
        "load_error": _AGENTBOARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentboard_available",
            "agentboard_memory_add",
            "agentboard_memory_search",
        ],
    }


__all__ = [
    "is_agentboard_available",
    "agentboard_memory_add",
    "agentboard_memory_search",
    "agentboard_get_info",
]

if _AGENTBOARD_AVAILABLE:
    _logger.info("AgentBoard adapter configured")
else:
    _logger.debug("AgentBoard adapter not configured")
