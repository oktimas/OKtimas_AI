"""RLM-AI-Studio integration for OKTIMAS.

RLM-AI-Studio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Malkavai-Misty/agentic-ai-demos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RLM_AI_STUDIO_URL',)
_RLM_AI_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RLM_AI_STUDIO_ENDPOINT = _val
        break
_RLM_AI_STUDIO_AVAILABLE = bool(_RLM_AI_STUDIO_ENDPOINT)
_RLM_AI_STUDIO_IMPORT_ERROR = None if _RLM_AI_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RLM-AI-Studio adapter"
)


_logger = logging.getLogger("oktimas.rlm_ai_studio")


def is_rlm_ai_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RLM_AI_STUDIO_AVAILABLE


def rlm_ai_studio_memory_add(text: str, namespace: str = "rlm_ai_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the RLM-AI-Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rlm_ai_studio_memory_search(query: str, namespace: str = "rlm_ai_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for RLM-AI-Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rlm_ai_studio_get_info() -> dict:
    """Return RLM-AI-Studio integration info for discovery/registry."""
    return {
        "name": "RLM-AI-Studio",
        "repo": "https://github.com/Malkavai-Misty/agentic-ai-demos",
        "license": "unverified",
        "kind": "adapter",
        "available": _RLM_AI_STUDIO_AVAILABLE,
        "load_error": _RLM_AI_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rlm_ai_studio_available",
            "rlm_ai_studio_memory_add",
            "rlm_ai_studio_memory_search",
        ],
    }


__all__ = [
    "is_rlm_ai_studio_available",
    "rlm_ai_studio_memory_add",
    "rlm_ai_studio_memory_search",
    "rlm_ai_studio_get_info",
]

if _RLM_AI_STUDIO_AVAILABLE:
    _logger.info("RLM-AI-Studio adapter configured")
else:
    _logger.debug("RLM-AI-Studio adapter not configured")
