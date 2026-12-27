"""AI-Infra-Guard integration for OKTIMAS.

AI-Infra-Guard (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tencent/ai-infra-guard

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENCENT_AI_INFRA_GUARD_URL',)
_TENCENT_AI_INFRA_GUARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENCENT_AI_INFRA_GUARD_ENDPOINT = _val
        break
_TENCENT_AI_INFRA_GUARD_AVAILABLE = bool(_TENCENT_AI_INFRA_GUARD_ENDPOINT)
_TENCENT_AI_INFRA_GUARD_IMPORT_ERROR = None if _TENCENT_AI_INFRA_GUARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Infra-Guard adapter"
)


_logger = logging.getLogger("oktimas.tencent_ai_infra_guard")


def is_tencent_ai_infra_guard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENCENT_AI_INFRA_GUARD_AVAILABLE


def tencent_ai_infra_guard_memory_add(text: str, namespace: str = "tencent_ai_infra_guard") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Infra-Guard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tencent_ai_infra_guard_memory_search(query: str, namespace: str = "tencent_ai_infra_guard", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Infra-Guard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tencent_ai_infra_guard_get_info() -> dict:
    """Return AI-Infra-Guard integration info for discovery/registry."""
    return {
        "name": "AI-Infra-Guard",
        "repo": "https://github.com/tencent/ai-infra-guard",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TENCENT_AI_INFRA_GUARD_AVAILABLE,
        "load_error": _TENCENT_AI_INFRA_GUARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tencent_ai_infra_guard_available",
            "tencent_ai_infra_guard_memory_add",
            "tencent_ai_infra_guard_memory_search",
        ],
    }


__all__ = [
    "is_tencent_ai_infra_guard_available",
    "tencent_ai_infra_guard_memory_add",
    "tencent_ai_infra_guard_memory_search",
    "tencent_ai_infra_guard_get_info",
]

if _TENCENT_AI_INFRA_GUARD_AVAILABLE:
    _logger.info("AI-Infra-Guard adapter configured")
else:
    _logger.debug("AI-Infra-Guard adapter not configured")
