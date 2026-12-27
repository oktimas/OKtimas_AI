"""Mr.-Ranedeer-AI-Tutor integration for OKTIMAS.

Mr.-Ranedeer-AI-Tutor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MR_RANEDEER_AI_TUTOR_URL',)
_MR_RANEDEER_AI_TUTOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MR_RANEDEER_AI_TUTOR_ENDPOINT = _val
        break
_MR_RANEDEER_AI_TUTOR_AVAILABLE = bool(_MR_RANEDEER_AI_TUTOR_ENDPOINT)
_MR_RANEDEER_AI_TUTOR_IMPORT_ERROR = None if _MR_RANEDEER_AI_TUTOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mr.-Ranedeer-AI-Tutor adapter"
)


_logger = logging.getLogger("oktimas.mr_ranedeer_ai_tutor")


def is_mr_ranedeer_ai_tutor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MR_RANEDEER_AI_TUTOR_AVAILABLE


def mr_ranedeer_ai_tutor_memory_add(text: str, namespace: str = "mr_ranedeer_ai_tutor") -> str:
    """Store a note in the OKTIMAS memory layer under the Mr.-Ranedeer-AI-Tutor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mr_ranedeer_ai_tutor_memory_search(query: str, namespace: str = "mr_ranedeer_ai_tutor", k: int = 3) -> list:
    """Search OKTIMAS memory for Mr.-Ranedeer-AI-Tutor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mr_ranedeer_ai_tutor_get_info() -> dict:
    """Return Mr.-Ranedeer-AI-Tutor integration info for discovery/registry."""
    return {
        "name": "Mr.-Ranedeer-AI-Tutor",
        "repo": "https://github.com/JushBJJ/Mr.-Ranedeer-AI-Tutor",
        "license": "unverified",
        "kind": "adapter",
        "available": _MR_RANEDEER_AI_TUTOR_AVAILABLE,
        "load_error": _MR_RANEDEER_AI_TUTOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mr_ranedeer_ai_tutor_available",
            "mr_ranedeer_ai_tutor_memory_add",
            "mr_ranedeer_ai_tutor_memory_search",
        ],
    }


__all__ = [
    "is_mr_ranedeer_ai_tutor_available",
    "mr_ranedeer_ai_tutor_memory_add",
    "mr_ranedeer_ai_tutor_memory_search",
    "mr_ranedeer_ai_tutor_get_info",
]

if _MR_RANEDEER_AI_TUTOR_AVAILABLE:
    _logger.info("Mr.-Ranedeer-AI-Tutor adapter configured")
else:
    _logger.debug("Mr.-Ranedeer-AI-Tutor adapter not configured")
