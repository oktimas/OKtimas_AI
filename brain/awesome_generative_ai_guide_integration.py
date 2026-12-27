"""awesome-generative-ai-guide integration for OKTIMAS.

awesome-generative-ai-guide (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aishwaryanr/awesome-generative-ai-guide

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_GENERATIVE_AI_GUIDE_URL',)
_AWESOME_GENERATIVE_AI_GUIDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_GENERATIVE_AI_GUIDE_ENDPOINT = _val
        break
_AWESOME_GENERATIVE_AI_GUIDE_AVAILABLE = bool(_AWESOME_GENERATIVE_AI_GUIDE_ENDPOINT)
_AWESOME_GENERATIVE_AI_GUIDE_IMPORT_ERROR = None if _AWESOME_GENERATIVE_AI_GUIDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-generative-ai-guide adapter"
)


_logger = logging.getLogger("oktimas.awesome_generative_ai_guide")


def is_awesome_generative_ai_guide_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_GENERATIVE_AI_GUIDE_AVAILABLE


def awesome_generative_ai_guide_memory_add(text: str, namespace: str = "awesome_generative_ai_guide") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-generative-ai-guide namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_generative_ai_guide_memory_search(query: str, namespace: str = "awesome_generative_ai_guide", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-generative-ai-guide notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_generative_ai_guide_get_info() -> dict:
    """Return awesome-generative-ai-guide integration info for discovery/registry."""
    return {
        "name": "awesome-generative-ai-guide",
        "repo": "https://github.com/aishwaryanr/awesome-generative-ai-guide",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_GENERATIVE_AI_GUIDE_AVAILABLE,
        "load_error": _AWESOME_GENERATIVE_AI_GUIDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_generative_ai_guide_available",
            "awesome_generative_ai_guide_memory_add",
            "awesome_generative_ai_guide_memory_search",
        ],
    }


__all__ = [
    "is_awesome_generative_ai_guide_available",
    "awesome_generative_ai_guide_memory_add",
    "awesome_generative_ai_guide_memory_search",
    "awesome_generative_ai_guide_get_info",
]

if _AWESOME_GENERATIVE_AI_GUIDE_AVAILABLE:
    _logger.info("awesome-generative-ai-guide adapter configured")
else:
    _logger.debug("awesome-generative-ai-guide adapter not configured")
