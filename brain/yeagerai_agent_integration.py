"""yeagerai agent integration for OKTIMAS.

yeagerai agent (MIT) [87] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/genlayerlabs/yeagerai-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YEAGERAI_AGENT_URL',)
_YEAGERAI_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YEAGERAI_AGENT_ENDPOINT = _val
        break
_YEAGERAI_AGENT_AVAILABLE = bool(_YEAGERAI_AGENT_ENDPOINT)
_YEAGERAI_AGENT_IMPORT_ERROR = None if _YEAGERAI_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yeagerai agent adapter"
)


_logger = logging.getLogger("oktimas.yeagerai_agent")


def is_yeagerai_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YEAGERAI_AGENT_AVAILABLE


def yeagerai_agent_memory_add(text: str, namespace: str = "yeagerai_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the yeagerai agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yeagerai_agent_memory_search(query: str, namespace: str = "yeagerai_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for yeagerai agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yeagerai_agent_get_info() -> dict:
    """Return yeagerai agent integration info for discovery/registry."""
    return {
        "name": "yeagerai agent",
        "repo": "https://github.com/genlayerlabs/yeagerai-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _YEAGERAI_AGENT_AVAILABLE,
        "load_error": _YEAGERAI_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yeagerai_agent_available",
            "yeagerai_agent_memory_add",
            "yeagerai_agent_memory_search",
        ],
    }


__all__ = [
    "is_yeagerai_agent_available",
    "yeagerai_agent_memory_add",
    "yeagerai_agent_memory_search",
    "yeagerai_agent_get_info",
]

if _YEAGERAI_AGENT_AVAILABLE:
    _logger.info("yeagerai agent adapter configured")
else:
    _logger.debug("yeagerai agent adapter not configured")
