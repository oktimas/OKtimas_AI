"""pipecat-ai/smart-turn integration for OKTIMAS.

pipecat-ai/smart-turn (unverified) [1069] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pipecat-ai/smart-turn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SMART_TURN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMART_TURN_ENDPOINT = _val
        break
_SMART_TURN_AVAILABLE = bool(_SMART_TURN_ENDPOINT)
_SMART_TURN_IMPORT_ERROR = None if _SMART_TURN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pipecat-ai/smart-turn adapter"
)


_logger = logging.getLogger("oktimas.smart_turn")


def is_smart_turn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMART_TURN_AVAILABLE


def smart_turn_memory_add(text: str, namespace: str = "smart_turn") -> str:
    """Store a note in the OKTIMAS memory layer under the pipecat-ai/smart-turn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smart_turn_memory_search(query: str, namespace: str = "smart_turn", k: int = 3) -> list:
    """Search OKTIMAS memory for pipecat-ai/smart-turn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smart_turn_get_info() -> dict:
    """Return pipecat-ai/smart-turn integration info for discovery/registry."""
    return {
        "name": "pipecat-ai/smart-turn",
        "repo": "https://github.com/pipecat-ai/smart-turn",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMART_TURN_AVAILABLE,
        "load_error": _SMART_TURN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smart_turn_available",
            "smart_turn_memory_add",
            "smart_turn_memory_search",
        ],
    }


__all__ = [
    "is_smart_turn_available",
    "smart_turn_memory_add",
    "smart_turn_memory_search",
    "smart_turn_get_info",
]

if _SMART_TURN_AVAILABLE:
    _logger.info("pipecat-ai/smart-turn adapter configured")
else:
    _logger.debug("pipecat-ai/smart-turn adapter not configured")
