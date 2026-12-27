"""Envoy AI Gateway integration for OKTIMAS.

Envoy AI Gateway (unverified) [236] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/theagentrouter/agent-router

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENVOY_AI_GATEWAY_URL',)
_ENVOY_AI_GATEWAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENVOY_AI_GATEWAY_ENDPOINT = _val
        break
_ENVOY_AI_GATEWAY_AVAILABLE = bool(_ENVOY_AI_GATEWAY_ENDPOINT)
_ENVOY_AI_GATEWAY_IMPORT_ERROR = None if _ENVOY_AI_GATEWAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Envoy AI Gateway adapter"
)


_logger = logging.getLogger("oktimas.envoy_ai_gateway")


def is_envoy_ai_gateway_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENVOY_AI_GATEWAY_AVAILABLE


def envoy_ai_gateway_memory_add(text: str, namespace: str = "envoy_ai_gateway") -> str:
    """Store a note in the OKTIMAS memory layer under the Envoy AI Gateway namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def envoy_ai_gateway_memory_search(query: str, namespace: str = "envoy_ai_gateway", k: int = 3) -> list:
    """Search OKTIMAS memory for Envoy AI Gateway notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def envoy_ai_gateway_get_info() -> dict:
    """Return Envoy AI Gateway integration info for discovery/registry."""
    return {
        "name": "Envoy AI Gateway",
        "repo": "https://github.com/theagentrouter/agent-router",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENVOY_AI_GATEWAY_AVAILABLE,
        "load_error": _ENVOY_AI_GATEWAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_envoy_ai_gateway_available",
            "envoy_ai_gateway_memory_add",
            "envoy_ai_gateway_memory_search",
        ],
    }


__all__ = [
    "is_envoy_ai_gateway_available",
    "envoy_ai_gateway_memory_add",
    "envoy_ai_gateway_memory_search",
    "envoy_ai_gateway_get_info",
]

if _ENVOY_AI_GATEWAY_AVAILABLE:
    _logger.info("Envoy AI Gateway adapter configured")
else:
    _logger.debug("Envoy AI Gateway adapter not configured")
