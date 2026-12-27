"""self-hosted-ai-starter-kit integration for OKTIMAS.

self-hosted-ai-starter-kit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/n8n-io/self-hosted-ai-starter-kit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SELF_HOSTED_AI_STARTER_KIT_URL',)
_SELF_HOSTED_AI_STARTER_KIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SELF_HOSTED_AI_STARTER_KIT_ENDPOINT = _val
        break
_SELF_HOSTED_AI_STARTER_KIT_AVAILABLE = bool(_SELF_HOSTED_AI_STARTER_KIT_ENDPOINT)
_SELF_HOSTED_AI_STARTER_KIT_IMPORT_ERROR = None if _SELF_HOSTED_AI_STARTER_KIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the self-hosted-ai-starter-kit adapter"
)


_logger = logging.getLogger("oktimas.self_hosted_ai_starter_kit")


def is_self_hosted_ai_starter_kit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SELF_HOSTED_AI_STARTER_KIT_AVAILABLE


def self_hosted_ai_starter_kit_memory_add(text: str, namespace: str = "self_hosted_ai_starter_kit") -> str:
    """Store a note in the OKTIMAS memory layer under the self-hosted-ai-starter-kit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def self_hosted_ai_starter_kit_memory_search(query: str, namespace: str = "self_hosted_ai_starter_kit", k: int = 3) -> list:
    """Search OKTIMAS memory for self-hosted-ai-starter-kit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def self_hosted_ai_starter_kit_get_info() -> dict:
    """Return self-hosted-ai-starter-kit integration info for discovery/registry."""
    return {
        "name": "self-hosted-ai-starter-kit",
        "repo": "https://github.com/n8n-io/self-hosted-ai-starter-kit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SELF_HOSTED_AI_STARTER_KIT_AVAILABLE,
        "load_error": _SELF_HOSTED_AI_STARTER_KIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_self_hosted_ai_starter_kit_available",
            "self_hosted_ai_starter_kit_memory_add",
            "self_hosted_ai_starter_kit_memory_search",
        ],
    }


__all__ = [
    "is_self_hosted_ai_starter_kit_available",
    "self_hosted_ai_starter_kit_memory_add",
    "self_hosted_ai_starter_kit_memory_search",
    "self_hosted_ai_starter_kit_get_info",
]

if _SELF_HOSTED_AI_STARTER_KIT_AVAILABLE:
    _logger.info("self-hosted-ai-starter-kit adapter configured")
else:
    _logger.debug("self-hosted-ai-starter-kit adapter not configured")
