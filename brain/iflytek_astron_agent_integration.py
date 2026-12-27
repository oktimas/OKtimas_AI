"""astron-agent integration for OKTIMAS.

astron-agent (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iflytek/astron-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IFLYTEK_ASTRON_AGENT_URL',)
_IFLYTEK_ASTRON_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IFLYTEK_ASTRON_AGENT_ENDPOINT = _val
        break
_IFLYTEK_ASTRON_AGENT_AVAILABLE = bool(_IFLYTEK_ASTRON_AGENT_ENDPOINT)
_IFLYTEK_ASTRON_AGENT_IMPORT_ERROR = None if _IFLYTEK_ASTRON_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the astron-agent adapter"
)


_logger = logging.getLogger("oktimas.iflytek_astron_agent")


def is_iflytek_astron_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IFLYTEK_ASTRON_AGENT_AVAILABLE


def iflytek_astron_agent_memory_add(text: str, namespace: str = "iflytek_astron_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the astron-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def iflytek_astron_agent_memory_search(query: str, namespace: str = "iflytek_astron_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for astron-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def iflytek_astron_agent_get_info() -> dict:
    """Return astron-agent integration info for discovery/registry."""
    return {
        "name": "astron-agent",
        "repo": "https://github.com/iflytek/astron-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _IFLYTEK_ASTRON_AGENT_AVAILABLE,
        "load_error": _IFLYTEK_ASTRON_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_iflytek_astron_agent_available",
            "iflytek_astron_agent_memory_add",
            "iflytek_astron_agent_memory_search",
        ],
    }


__all__ = [
    "is_iflytek_astron_agent_available",
    "iflytek_astron_agent_memory_add",
    "iflytek_astron_agent_memory_search",
    "iflytek_astron_agent_get_info",
]

if _IFLYTEK_ASTRON_AGENT_AVAILABLE:
    _logger.info("astron-agent adapter configured")
else:
    _logger.debug("astron-agent adapter not configured")
