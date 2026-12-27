"""ai-website-cloner-template integration for OKTIMAS.

ai-website-cloner-template (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jcodesmore/ai-website-cloner-template

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_WEBSITE_CLONER_TEMPLATE_URL',)
_AI_WEBSITE_CLONER_TEMPLATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_WEBSITE_CLONER_TEMPLATE_ENDPOINT = _val
        break
_AI_WEBSITE_CLONER_TEMPLATE_AVAILABLE = bool(_AI_WEBSITE_CLONER_TEMPLATE_ENDPOINT)
_AI_WEBSITE_CLONER_TEMPLATE_IMPORT_ERROR = None if _AI_WEBSITE_CLONER_TEMPLATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-website-cloner-template adapter"
)


_logger = logging.getLogger("oktimas.ai_website_cloner_template")


def is_ai_website_cloner_template_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_WEBSITE_CLONER_TEMPLATE_AVAILABLE


def ai_website_cloner_template_memory_add(text: str, namespace: str = "ai_website_cloner_template") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-website-cloner-template namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_website_cloner_template_memory_search(query: str, namespace: str = "ai_website_cloner_template", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-website-cloner-template notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_website_cloner_template_get_info() -> dict:
    """Return ai-website-cloner-template integration info for discovery/registry."""
    return {
        "name": "ai-website-cloner-template",
        "repo": "https://github.com/jcodesmore/ai-website-cloner-template",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_WEBSITE_CLONER_TEMPLATE_AVAILABLE,
        "load_error": _AI_WEBSITE_CLONER_TEMPLATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_website_cloner_template_available",
            "ai_website_cloner_template_memory_add",
            "ai_website_cloner_template_memory_search",
        ],
    }


__all__ = [
    "is_ai_website_cloner_template_available",
    "ai_website_cloner_template_memory_add",
    "ai_website_cloner_template_memory_search",
    "ai_website_cloner_template_get_info",
]

if _AI_WEBSITE_CLONER_TEMPLATE_AVAILABLE:
    _logger.info("ai-website-cloner-template adapter configured")
else:
    _logger.debug("ai-website-cloner-template adapter not configured")
