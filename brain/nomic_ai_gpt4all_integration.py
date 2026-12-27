"""gpt4all integration for OKTIMAS.

gpt4all (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nomic-ai/gpt4all

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOMIC_AI_GPT4ALL_URL',)
_NOMIC_AI_GPT4ALL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOMIC_AI_GPT4ALL_ENDPOINT = _val
        break
_NOMIC_AI_GPT4ALL_AVAILABLE = bool(_NOMIC_AI_GPT4ALL_ENDPOINT)
_NOMIC_AI_GPT4ALL_IMPORT_ERROR = None if _NOMIC_AI_GPT4ALL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gpt4all adapter"
)


_logger = logging.getLogger("oktimas.nomic_ai_gpt4all")


def is_nomic_ai_gpt4all_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOMIC_AI_GPT4ALL_AVAILABLE


def nomic_ai_gpt4all_memory_add(text: str, namespace: str = "nomic_ai_gpt4all") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt4all namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nomic_ai_gpt4all_memory_search(query: str, namespace: str = "nomic_ai_gpt4all", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt4all notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nomic_ai_gpt4all_get_info() -> dict:
    """Return gpt4all integration info for discovery/registry."""
    return {
        "name": "gpt4all",
        "repo": "https://github.com/nomic-ai/gpt4all",
        "license": "MIT",
        "kind": "adapter",
        "available": _NOMIC_AI_GPT4ALL_AVAILABLE,
        "load_error": _NOMIC_AI_GPT4ALL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nomic_ai_gpt4all_available",
            "nomic_ai_gpt4all_memory_add",
            "nomic_ai_gpt4all_memory_search",
        ],
    }


__all__ = [
    "is_nomic_ai_gpt4all_available",
    "nomic_ai_gpt4all_memory_add",
    "nomic_ai_gpt4all_memory_search",
    "nomic_ai_gpt4all_get_info",
]

if _NOMIC_AI_GPT4ALL_AVAILABLE:
    _logger.info("gpt4all adapter configured")
else:
    _logger.debug("gpt4all adapter not configured")
