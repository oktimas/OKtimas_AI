"""cohere-ai/cohere-python integration for OKTIMAS.

cohere-ai/cohere-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cohere-ai/cohere-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COHERE_AI_COHERE_PYTHON_URL',)
_COHERE_AI_COHERE_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COHERE_AI_COHERE_PYTHON_ENDPOINT = _val
        break
_COHERE_AI_COHERE_PYTHON_AVAILABLE = bool(_COHERE_AI_COHERE_PYTHON_ENDPOINT)
_COHERE_AI_COHERE_PYTHON_IMPORT_ERROR = None if _COHERE_AI_COHERE_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cohere-ai/cohere-python adapter"
)


_logger = logging.getLogger("oktimas.cohere_ai_cohere_python")


def is_cohere_ai_cohere_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COHERE_AI_COHERE_PYTHON_AVAILABLE


def cohere_ai_cohere_python_memory_add(text: str, namespace: str = "cohere_ai_cohere_python") -> str:
    """Store a note in the OKTIMAS memory layer under the cohere-ai/cohere-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cohere_ai_cohere_python_memory_search(query: str, namespace: str = "cohere_ai_cohere_python", k: int = 3) -> list:
    """Search OKTIMAS memory for cohere-ai/cohere-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cohere_ai_cohere_python_get_info() -> dict:
    """Return cohere-ai/cohere-python integration info for discovery/registry."""
    return {
        "name": "cohere-ai/cohere-python",
        "repo": "https://github.com/cohere-ai/cohere-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _COHERE_AI_COHERE_PYTHON_AVAILABLE,
        "load_error": _COHERE_AI_COHERE_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cohere_ai_cohere_python_available",
            "cohere_ai_cohere_python_memory_add",
            "cohere_ai_cohere_python_memory_search",
        ],
    }


__all__ = [
    "is_cohere_ai_cohere_python_available",
    "cohere_ai_cohere_python_memory_add",
    "cohere_ai_cohere_python_memory_search",
    "cohere_ai_cohere_python_get_info",
]

if _COHERE_AI_COHERE_PYTHON_AVAILABLE:
    _logger.info("cohere-ai/cohere-python adapter configured")
else:
    _logger.debug("cohere-ai/cohere-python adapter not configured")
