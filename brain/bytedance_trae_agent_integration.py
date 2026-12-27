"""trae-agent integration for OKTIMAS.

trae-agent (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bytedance/trae-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BYTEDANCE_TRAE_AGENT_URL',)
_BYTEDANCE_TRAE_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BYTEDANCE_TRAE_AGENT_ENDPOINT = _val
        break
_BYTEDANCE_TRAE_AGENT_AVAILABLE = bool(_BYTEDANCE_TRAE_AGENT_ENDPOINT)
_BYTEDANCE_TRAE_AGENT_IMPORT_ERROR = None if _BYTEDANCE_TRAE_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the trae-agent adapter"
)


_logger = logging.getLogger("oktimas.bytedance_trae_agent")


def is_bytedance_trae_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BYTEDANCE_TRAE_AGENT_AVAILABLE


def bytedance_trae_agent_memory_add(text: str, namespace: str = "bytedance_trae_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the trae-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bytedance_trae_agent_memory_search(query: str, namespace: str = "bytedance_trae_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for trae-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bytedance_trae_agent_get_info() -> dict:
    """Return trae-agent integration info for discovery/registry."""
    return {
        "name": "trae-agent",
        "repo": "https://github.com/bytedance/trae-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _BYTEDANCE_TRAE_AGENT_AVAILABLE,
        "load_error": _BYTEDANCE_TRAE_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bytedance_trae_agent_available",
            "bytedance_trae_agent_memory_add",
            "bytedance_trae_agent_memory_search",
        ],
    }


__all__ = [
    "is_bytedance_trae_agent_available",
    "bytedance_trae_agent_memory_add",
    "bytedance_trae_agent_memory_search",
    "bytedance_trae_agent_get_info",
]

if _BYTEDANCE_TRAE_AGENT_AVAILABLE:
    _logger.info("trae-agent adapter configured")
else:
    _logger.debug("trae-agent adapter not configured")
