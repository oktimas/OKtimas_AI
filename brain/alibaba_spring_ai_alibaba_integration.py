"""spring-ai-alibaba integration for OKTIMAS.

spring-ai-alibaba (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba/spring-ai-alibaba

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALIBABA_SPRING_AI_ALIBABA_URL',)
_ALIBABA_SPRING_AI_ALIBABA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALIBABA_SPRING_AI_ALIBABA_ENDPOINT = _val
        break
_ALIBABA_SPRING_AI_ALIBABA_AVAILABLE = bool(_ALIBABA_SPRING_AI_ALIBABA_ENDPOINT)
_ALIBABA_SPRING_AI_ALIBABA_IMPORT_ERROR = None if _ALIBABA_SPRING_AI_ALIBABA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the spring-ai-alibaba adapter"
)


_logger = logging.getLogger("oktimas.alibaba_spring_ai_alibaba")


def is_alibaba_spring_ai_alibaba_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALIBABA_SPRING_AI_ALIBABA_AVAILABLE


def alibaba_spring_ai_alibaba_memory_add(text: str, namespace: str = "alibaba_spring_ai_alibaba") -> str:
    """Store a note in the OKTIMAS memory layer under the spring-ai-alibaba namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def alibaba_spring_ai_alibaba_memory_search(query: str, namespace: str = "alibaba_spring_ai_alibaba", k: int = 3) -> list:
    """Search OKTIMAS memory for spring-ai-alibaba notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def alibaba_spring_ai_alibaba_get_info() -> dict:
    """Return spring-ai-alibaba integration info for discovery/registry."""
    return {
        "name": "spring-ai-alibaba",
        "repo": "https://github.com/alibaba/spring-ai-alibaba",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _ALIBABA_SPRING_AI_ALIBABA_AVAILABLE,
        "load_error": _ALIBABA_SPRING_AI_ALIBABA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_alibaba_spring_ai_alibaba_available",
            "alibaba_spring_ai_alibaba_memory_add",
            "alibaba_spring_ai_alibaba_memory_search",
        ],
    }


__all__ = [
    "is_alibaba_spring_ai_alibaba_available",
    "alibaba_spring_ai_alibaba_memory_add",
    "alibaba_spring_ai_alibaba_memory_search",
    "alibaba_spring_ai_alibaba_get_info",
]

if _ALIBABA_SPRING_AI_ALIBABA_AVAILABLE:
    _logger.info("spring-ai-alibaba adapter configured")
else:
    _logger.debug("spring-ai-alibaba adapter not configured")
