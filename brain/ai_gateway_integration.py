"""envoy-ai-gateway integration for OKTIMAS.

envoy-ai-gateway (unverified) [1503] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theagentrouter/agent-router

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AI_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_GATEWAY_ENDPOINT = _val
        break
_AI_GATEWAY_AVAILABLE = bool(_AI_GATEWAY_ENDPOINT)
_AI_GATEWAY_IMPORT_ERROR = None if _AI_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the envoy-ai-gateway adapter"
)


_logger = logging.getLogger("oktimas.ai_gateway")


def is_ai_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_GATEWAY_AVAILABLE


def ai_gateway_memory_add(text: str, namespace: str = "ai_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the envoy-ai-gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_gateway_memory_search(query: str, namespace: str = "ai_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for envoy-ai-gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_gateway_get_info() -> dict:
    """Return envoy-ai-gateway integration info for discovery/registry."""
    return {
        "name": "envoy-ai-gateway",
        "repo": "https://github.com/theagentrouter/agent-router",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_GATEWAY_AVAILABLE,
        "load_error": _AI_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_gateway_available",
            "ai_gateway_memory_add",
            "ai_gateway_memory_search",
        ],
    }


__all__ = [
    "is_ai_gateway_available",
    "ai_gateway_memory_add",
    "ai_gateway_memory_search",
    "ai_gateway_get_info",
]

if _AI_GATEWAY_AVAILABLE:
    _logger.info("envoy-ai-gateway adapter configured")
else:
    _logger.debug("envoy-ai-gateway adapter not configured")
