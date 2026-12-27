"""agent-native integration for OKTIMAS.

agent-native (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/builderio/agent-native

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BUILDERIO_AGENT_NATIVE_URL',)
_BUILDERIO_AGENT_NATIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BUILDERIO_AGENT_NATIVE_ENDPOINT = _val
        break
_BUILDERIO_AGENT_NATIVE_AVAILABLE = bool(_BUILDERIO_AGENT_NATIVE_ENDPOINT)
_BUILDERIO_AGENT_NATIVE_IMPORT_ERROR = None if _BUILDERIO_AGENT_NATIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-native adapter"
)


_logger = logging.getLogger("oktimas.builderio_agent_native")


def is_builderio_agent_native_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BUILDERIO_AGENT_NATIVE_AVAILABLE


def builderio_agent_native_memory_add(text: str, namespace: str = "builderio_agent_native") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-native namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def builderio_agent_native_memory_search(query: str, namespace: str = "builderio_agent_native", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-native notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def builderio_agent_native_get_info() -> dict:
    """Return agent-native integration info for discovery/registry."""
    return {
        "name": "agent-native",
        "repo": "https://github.com/builderio/agent-native",
        "license": "MIT",
        "kind": "adapter",
        "available": _BUILDERIO_AGENT_NATIVE_AVAILABLE,
        "load_error": _BUILDERIO_AGENT_NATIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_builderio_agent_native_available",
            "builderio_agent_native_memory_add",
            "builderio_agent_native_memory_search",
        ],
    }


__all__ = [
    "is_builderio_agent_native_available",
    "builderio_agent_native_memory_add",
    "builderio_agent_native_memory_search",
    "builderio_agent_native_get_info",
]

if _BUILDERIO_AGENT_NATIVE_AVAILABLE:
    _logger.info("agent-native adapter configured")
else:
    _logger.debug("agent-native adapter not configured")
