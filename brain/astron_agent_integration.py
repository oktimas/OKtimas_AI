"""astron-agent integration for OKTIMAS.

astron-agent (Apache-2.0) [47] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iflytek/astron-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASTRON_AGENT_URL',)
_ASTRON_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRON_AGENT_ENDPOINT = _val
        break
_ASTRON_AGENT_AVAILABLE = bool(_ASTRON_AGENT_ENDPOINT)
_ASTRON_AGENT_IMPORT_ERROR = None if _ASTRON_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the astron-agent adapter"
)


_logger = logging.getLogger("oktimas.astron_agent")


def is_astron_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRON_AGENT_AVAILABLE


def astron_agent_memory_add(text: str, namespace: str = "astron_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the astron-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astron_agent_memory_search(query: str, namespace: str = "astron_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for astron-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astron_agent_get_info() -> dict:
    """Return astron-agent integration info for discovery/registry."""
    return {
        "name": "astron-agent",
        "repo": "https://github.com/iflytek/astron-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ASTRON_AGENT_AVAILABLE,
        "load_error": _ASTRON_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astron_agent_available",
            "astron_agent_memory_add",
            "astron_agent_memory_search",
        ],
    }


__all__ = [
    "is_astron_agent_available",
    "astron_agent_memory_add",
    "astron_agent_memory_search",
    "astron_agent_get_info",
]

if _ASTRON_AGENT_AVAILABLE:
    _logger.info("astron-agent adapter configured")
else:
    _logger.debug("astron-agent adapter not configured")
