"""LinkedIn AI integration for OKTIMAS.

LinkedIn AI (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bugijo/linkedin-ai-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINKEDIN_AI_URL',)
_LINKEDIN_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINKEDIN_AI_ENDPOINT = _val
        break
_LINKEDIN_AI_AVAILABLE = bool(_LINKEDIN_AI_ENDPOINT)
_LINKEDIN_AI_IMPORT_ERROR = None if _LINKEDIN_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LinkedIn AI adapter"
)


_logger = logging.getLogger("oktimas.linkedin_ai")


def is_linkedin_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINKEDIN_AI_AVAILABLE


def linkedin_ai_memory_add(text: str, namespace: str = "linkedin_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the LinkedIn AI namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linkedin_ai_memory_search(query: str, namespace: str = "linkedin_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for LinkedIn AI notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linkedin_ai_get_info() -> dict:
    """Return LinkedIn AI integration info for discovery/registry."""
    return {
        "name": "LinkedIn AI",
        "repo": "https://github.com/bugijo/linkedin-ai-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINKEDIN_AI_AVAILABLE,
        "load_error": _LINKEDIN_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linkedin_ai_available",
            "linkedin_ai_memory_add",
            "linkedin_ai_memory_search",
        ],
    }


__all__ = [
    "is_linkedin_ai_available",
    "linkedin_ai_memory_add",
    "linkedin_ai_memory_search",
    "linkedin_ai_get_info",
]

if _LINKEDIN_AI_AVAILABLE:
    _logger.info("LinkedIn AI adapter configured")
else:
    _logger.debug("LinkedIn AI adapter not configured")
