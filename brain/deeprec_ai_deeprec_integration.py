"""DeepRec-AI/DeepRec integration for OKTIMAS.

DeepRec-AI/DeepRec (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/DeepRec-AI/DeepRec

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPREC_AI_DEEPREC_URL',)
_DEEPREC_AI_DEEPREC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPREC_AI_DEEPREC_ENDPOINT = _val
        break
_DEEPREC_AI_DEEPREC_AVAILABLE = bool(_DEEPREC_AI_DEEPREC_ENDPOINT)
_DEEPREC_AI_DEEPREC_IMPORT_ERROR = None if _DEEPREC_AI_DEEPREC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DeepRec-AI/DeepRec adapter"
)


_logger = logging.getLogger("oktimas.deeprec_ai_deeprec")


def is_deeprec_ai_deeprec_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPREC_AI_DEEPREC_AVAILABLE


def deeprec_ai_deeprec_memory_add(text: str, namespace: str = "deeprec_ai_deeprec") -> str:
    """Store a note in the OKTIMAS memory layer under the DeepRec-AI/DeepRec namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deeprec_ai_deeprec_memory_search(query: str, namespace: str = "deeprec_ai_deeprec", k: int = 3) -> list:
    """Search OKTIMAS memory for DeepRec-AI/DeepRec notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deeprec_ai_deeprec_get_info() -> dict:
    """Return DeepRec-AI/DeepRec integration info for discovery/registry."""
    return {
        "name": "DeepRec-AI/DeepRec",
        "repo": "https://github.com/DeepRec-AI/DeepRec",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPREC_AI_DEEPREC_AVAILABLE,
        "load_error": _DEEPREC_AI_DEEPREC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deeprec_ai_deeprec_available",
            "deeprec_ai_deeprec_memory_add",
            "deeprec_ai_deeprec_memory_search",
        ],
    }


__all__ = [
    "is_deeprec_ai_deeprec_available",
    "deeprec_ai_deeprec_memory_add",
    "deeprec_ai_deeprec_memory_search",
    "deeprec_ai_deeprec_get_info",
]

if _DEEPREC_AI_DEEPREC_AVAILABLE:
    _logger.info("DeepRec-AI/DeepRec adapter configured")
else:
    _logger.debug("DeepRec-AI/DeepRec adapter not configured")
