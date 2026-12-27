"""natively-cluely-ai-assistant integration for OKTIMAS.

natively-cluely-ai-assistant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Natively-AI-assistant/natively-cluely-ai-assistant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NATIVELY_CLUELY_AI_ASSISTANT_URL',)
_NATIVELY_CLUELY_AI_ASSISTANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NATIVELY_CLUELY_AI_ASSISTANT_ENDPOINT = _val
        break
_NATIVELY_CLUELY_AI_ASSISTANT_AVAILABLE = bool(_NATIVELY_CLUELY_AI_ASSISTANT_ENDPOINT)
_NATIVELY_CLUELY_AI_ASSISTANT_IMPORT_ERROR = None if _NATIVELY_CLUELY_AI_ASSISTANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the natively-cluely-ai-assistant adapter"
)


_logger = logging.getLogger("oktimas.natively_cluely_ai_assistant")


def is_natively_cluely_ai_assistant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NATIVELY_CLUELY_AI_ASSISTANT_AVAILABLE


def natively_cluely_ai_assistant_memory_add(text: str, namespace: str = "natively_cluely_ai_assistant") -> str:
    """Store a note in the OKTIMAS memory layer under the natively-cluely-ai-assistant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def natively_cluely_ai_assistant_memory_search(query: str, namespace: str = "natively_cluely_ai_assistant", k: int = 3) -> list:
    """Search OKTIMAS memory for natively-cluely-ai-assistant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def natively_cluely_ai_assistant_get_info() -> dict:
    """Return natively-cluely-ai-assistant integration info for discovery/registry."""
    return {
        "name": "natively-cluely-ai-assistant",
        "repo": "https://github.com/Natively-AI-assistant/natively-cluely-ai-assistant",
        "license": "unverified",
        "kind": "adapter",
        "available": _NATIVELY_CLUELY_AI_ASSISTANT_AVAILABLE,
        "load_error": _NATIVELY_CLUELY_AI_ASSISTANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_natively_cluely_ai_assistant_available",
            "natively_cluely_ai_assistant_memory_add",
            "natively_cluely_ai_assistant_memory_search",
        ],
    }


__all__ = [
    "is_natively_cluely_ai_assistant_available",
    "natively_cluely_ai_assistant_memory_add",
    "natively_cluely_ai_assistant_memory_search",
    "natively_cluely_ai_assistant_get_info",
]

if _NATIVELY_CLUELY_AI_ASSISTANT_AVAILABLE:
    _logger.info("natively-cluely-ai-assistant adapter configured")
else:
    _logger.debug("natively-cluely-ai-assistant adapter not configured")
