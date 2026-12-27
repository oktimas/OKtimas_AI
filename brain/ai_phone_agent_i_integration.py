"""ai-phone-agent integration for OKTIMAS.

ai-phone-agent (MIT) [49] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bobbylkchao/ai-phone-agent

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_PHONE_AGENT_I_URL',)
_AI_PHONE_AGENT_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_PHONE_AGENT_I_ENDPOINT = _val
        break
_AI_PHONE_AGENT_I_AVAILABLE = bool(_AI_PHONE_AGENT_I_ENDPOINT)
_AI_PHONE_AGENT_I_IMPORT_ERROR = None if _AI_PHONE_AGENT_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-phone-agent adapter"
)


_logger = logging.getLogger("oktimas.ai_phone_agent_i")


def is_ai_phone_agent_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_PHONE_AGENT_I_AVAILABLE


def ai_phone_agent_i_memory_add(text: str, namespace: str = "ai_phone_agent_i") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-phone-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_phone_agent_i_memory_search(query: str, namespace: str = "ai_phone_agent_i", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-phone-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_phone_agent_i_get_info() -> dict:
    """Return ai-phone-agent integration info for discovery/registry."""
    return {
        "name": "ai-phone-agent",
        "repo": "https://github.com/bobbylkchao/ai-phone-agent",
        "license": "MIT",
        "kind": "adapter",
        "available": _AI_PHONE_AGENT_I_AVAILABLE,
        "load_error": _AI_PHONE_AGENT_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_phone_agent_i_available",
            "ai_phone_agent_i_memory_add",
            "ai_phone_agent_i_memory_search",
        ],
    }


__all__ = [
    "is_ai_phone_agent_i_available",
    "ai_phone_agent_i_memory_add",
    "ai_phone_agent_i_memory_search",
    "ai_phone_agent_i_get_info",
]

if _AI_PHONE_AGENT_I_AVAILABLE:
    _logger.info("ai-phone-agent adapter configured")
else:
    _logger.debug("ai-phone-agent adapter not configured")
