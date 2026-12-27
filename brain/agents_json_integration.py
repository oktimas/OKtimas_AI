"""agents.json integration for OKTIMAS.

agents.json (unverified) [226] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wild-card-ai/agents-json

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTS_JSON_URL',)
_AGENTS_JSON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTS_JSON_ENDPOINT = _val
        break
_AGENTS_JSON_AVAILABLE = bool(_AGENTS_JSON_ENDPOINT)
_AGENTS_JSON_IMPORT_ERROR = None if _AGENTS_JSON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agents.json adapter"
)


_logger = logging.getLogger("oktimas.agents_json")


def is_agents_json_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTS_JSON_AVAILABLE


def agents_json_memory_add(text: str, namespace: str = "agents_json") -> str:
    """Store a note in the OKTIMAS memory layer under the agents.json namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_json_memory_search(query: str, namespace: str = "agents_json", k: int = 3) -> list:
    """Search OKTIMAS memory for agents.json notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_json_get_info() -> dict:
    """Return agents.json integration info for discovery/registry."""
    return {
        "name": "agents.json",
        "repo": "https://github.com/wild-card-ai/agents-json",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTS_JSON_AVAILABLE,
        "load_error": _AGENTS_JSON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agents_json_available",
            "agents_json_memory_add",
            "agents_json_memory_search",
        ],
    }


__all__ = [
    "is_agents_json_available",
    "agents_json_memory_add",
    "agents_json_memory_search",
    "agents_json_get_info",
]

if _AGENTS_JSON_AVAILABLE:
    _logger.info("agents.json adapter configured")
else:
    _logger.debug("agents.json adapter not configured")
