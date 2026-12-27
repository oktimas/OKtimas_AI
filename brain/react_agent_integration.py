"""react agent integration for OKTIMAS.

react agent (MIT) [29] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eylonmiz/react-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REACT_AGENT_URL',)
_REACT_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REACT_AGENT_ENDPOINT = _val
        break
_REACT_AGENT_AVAILABLE = bool(_REACT_AGENT_ENDPOINT)
_REACT_AGENT_IMPORT_ERROR = None if _REACT_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the react agent adapter"
)


_logger = logging.getLogger("oktimas.react_agent")


def is_react_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REACT_AGENT_AVAILABLE


def react_agent_memory_add(text: str, namespace: str = "react_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the react agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def react_agent_memory_search(query: str, namespace: str = "react_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for react agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def react_agent_get_info() -> dict:
    """Return react agent integration info for discovery/registry."""
    return {
        "name": "react agent",
        "repo": "https://github.com/eylonmiz/react-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _REACT_AGENT_AVAILABLE,
        "load_error": _REACT_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_react_agent_available",
            "react_agent_memory_add",
            "react_agent_memory_search",
        ],
    }


__all__ = [
    "is_react_agent_available",
    "react_agent_memory_add",
    "react_agent_memory_search",
    "react_agent_get_info",
]

if _REACT_AGENT_AVAILABLE:
    _logger.info("react agent adapter configured")
else:
    _logger.debug("react agent adapter not configured")
