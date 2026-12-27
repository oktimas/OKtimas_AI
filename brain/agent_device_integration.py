"""agent-device integration for OKTIMAS.

agent-device (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/callstack/agent-device

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_DEVICE_URL',)
_AGENT_DEVICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_DEVICE_ENDPOINT = _val
        break
_AGENT_DEVICE_AVAILABLE = bool(_AGENT_DEVICE_ENDPOINT)
_AGENT_DEVICE_IMPORT_ERROR = None if _AGENT_DEVICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-device adapter"
)


_logger = logging.getLogger("oktimas.agent_device")


def is_agent_device_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_DEVICE_AVAILABLE


def agent_device_memory_add(text: str, namespace: str = "agent_device") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-device namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_device_memory_search(query: str, namespace: str = "agent_device", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-device notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_device_get_info() -> dict:
    """Return agent-device integration info for discovery/registry."""
    return {
        "name": "agent-device",
        "repo": "https://github.com/callstack/agent-device",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_DEVICE_AVAILABLE,
        "load_error": _AGENT_DEVICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_device_available",
            "agent_device_memory_add",
            "agent_device_memory_search",
        ],
    }


__all__ = [
    "is_agent_device_available",
    "agent_device_memory_add",
    "agent_device_memory_search",
    "agent_device_get_info",
]

if _AGENT_DEVICE_AVAILABLE:
    _logger.info("agent-device adapter configured")
else:
    _logger.debug("agent-device adapter not configured")
