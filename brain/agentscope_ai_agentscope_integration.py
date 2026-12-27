"""agentscope integration for OKTIMAS.

agentscope (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentscope-ai/agentscope

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTSCOPE_AI_AGENTSCOPE_URL',)
_AGENTSCOPE_AI_AGENTSCOPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTSCOPE_AI_AGENTSCOPE_ENDPOINT = _val
        break
_AGENTSCOPE_AI_AGENTSCOPE_AVAILABLE = bool(_AGENTSCOPE_AI_AGENTSCOPE_ENDPOINT)
_AGENTSCOPE_AI_AGENTSCOPE_IMPORT_ERROR = None if _AGENTSCOPE_AI_AGENTSCOPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentscope adapter"
)


_logger = logging.getLogger("oktimas.agentscope_ai_agentscope")


def is_agentscope_ai_agentscope_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTSCOPE_AI_AGENTSCOPE_AVAILABLE


def agentscope_ai_agentscope_memory_add(text: str, namespace: str = "agentscope_ai_agentscope") -> str:
    """Store a note in the OKTIMAS memory layer under the agentscope namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentscope_ai_agentscope_memory_search(query: str, namespace: str = "agentscope_ai_agentscope", k: int = 3) -> list:
    """Search OKTIMAS memory for agentscope notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentscope_ai_agentscope_get_info() -> dict:
    """Return agentscope integration info for discovery/registry."""
    return {
        "name": "agentscope",
        "repo": "https://github.com/agentscope-ai/agentscope",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _AGENTSCOPE_AI_AGENTSCOPE_AVAILABLE,
        "load_error": _AGENTSCOPE_AI_AGENTSCOPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentscope_ai_agentscope_available",
            "agentscope_ai_agentscope_memory_add",
            "agentscope_ai_agentscope_memory_search",
        ],
    }


__all__ = [
    "is_agentscope_ai_agentscope_available",
    "agentscope_ai_agentscope_memory_add",
    "agentscope_ai_agentscope_memory_search",
    "agentscope_ai_agentscope_get_info",
]

if _AGENTSCOPE_AI_AGENTSCOPE_AVAILABLE:
    _logger.info("agentscope adapter configured")
else:
    _logger.debug("agentscope adapter not configured")
