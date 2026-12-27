"""Generative AI for Beginners integration for OKTIMAS.

Generative AI for Beginners (MIT) [347] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/generative-ai-for-beginners

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GENAI_COURSE_DIR',)
_GENAI_BEGINNERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GENAI_BEGINNERS_ENDPOINT = _val
        break
_GENAI_BEGINNERS_AVAILABLE = bool(_GENAI_BEGINNERS_ENDPOINT)
_GENAI_BEGINNERS_IMPORT_ERROR = None if _GENAI_BEGINNERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Generative AI for Beginners adapter"
)


_logger = logging.getLogger("oktimas.genai_beginners")


def is_genai_beginners_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GENAI_BEGINNERS_AVAILABLE


def genai_beginners_memory_add(text: str, namespace: str = "genai_beginners") -> str:
    """Store a note in the OKTIMAS memory layer under the Generative AI for Beginners namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def genai_beginners_memory_search(query: str, namespace: str = "genai_beginners", k: int = 3) -> list:
    """Search OKTIMAS memory for Generative AI for Beginners notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def genai_beginners_get_info() -> dict:
    """Return Generative AI for Beginners integration info for discovery/registry."""
    return {
        "name": "Generative AI for Beginners",
        "repo": "https://github.com/microsoft/generative-ai-for-beginners",
        "license": "MIT",
        "kind": "adapter",
        "available": _GENAI_BEGINNERS_AVAILABLE,
        "load_error": _GENAI_BEGINNERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_genai_beginners_available",
            "genai_beginners_memory_add",
            "genai_beginners_memory_search",
        ],
    }


__all__ = [
    "is_genai_beginners_available",
    "genai_beginners_memory_add",
    "genai_beginners_memory_search",
    "genai_beginners_get_info",
]

if _GENAI_BEGINNERS_AVAILABLE:
    _logger.info("Generative AI for Beginners adapter configured")
else:
    _logger.debug("Generative AI for Beginners adapter not configured")
