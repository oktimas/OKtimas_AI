"""LiveKit Agents Playground integration for OKTIMAS.

LiveKit Agents Playground (unverified) [135] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/livekit/agents-playground

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIVEKIT_AGENTS_PLAYGROUND_URL',)
_LIVEKIT_AGENTS_PLAYGROUND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIVEKIT_AGENTS_PLAYGROUND_ENDPOINT = _val
        break
_LIVEKIT_AGENTS_PLAYGROUND_AVAILABLE = bool(_LIVEKIT_AGENTS_PLAYGROUND_ENDPOINT)
_LIVEKIT_AGENTS_PLAYGROUND_IMPORT_ERROR = None if _LIVEKIT_AGENTS_PLAYGROUND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LiveKit Agents Playground adapter"
)


_logger = logging.getLogger("oktimas.livekit_agents_playground")


def is_livekit_agents_playground_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIVEKIT_AGENTS_PLAYGROUND_AVAILABLE


def livekit_agents_playground_memory_add(text: str, namespace: str = "livekit_agents_playground") -> str:
    """Store a note in the OKTIMAS memory layer under the LiveKit Agents Playground namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def livekit_agents_playground_memory_search(query: str, namespace: str = "livekit_agents_playground", k: int = 3) -> list:
    """Search OKTIMAS memory for LiveKit Agents Playground notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def livekit_agents_playground_get_info() -> dict:
    """Return LiveKit Agents Playground integration info for discovery/registry."""
    return {
        "name": "LiveKit Agents Playground",
        "repo": "https://github.com/livekit/agents-playground",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIVEKIT_AGENTS_PLAYGROUND_AVAILABLE,
        "load_error": _LIVEKIT_AGENTS_PLAYGROUND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_livekit_agents_playground_available",
            "livekit_agents_playground_memory_add",
            "livekit_agents_playground_memory_search",
        ],
    }


__all__ = [
    "is_livekit_agents_playground_available",
    "livekit_agents_playground_memory_add",
    "livekit_agents_playground_memory_search",
    "livekit_agents_playground_get_info",
]

if _LIVEKIT_AGENTS_PLAYGROUND_AVAILABLE:
    _logger.info("LiveKit Agents Playground adapter configured")
else:
    _logger.debug("LiveKit Agents Playground adapter not configured")
