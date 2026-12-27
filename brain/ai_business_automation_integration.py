"""AI-Business-Automation integration for OKTIMAS.

AI-Business-Automation (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/danish08654/ai-business-automation-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_BUSINESS_AUTOMATION_URL',)
_AI_BUSINESS_AUTOMATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_BUSINESS_AUTOMATION_ENDPOINT = _val
        break
_AI_BUSINESS_AUTOMATION_AVAILABLE = bool(_AI_BUSINESS_AUTOMATION_ENDPOINT)
_AI_BUSINESS_AUTOMATION_IMPORT_ERROR = None if _AI_BUSINESS_AUTOMATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AI-Business-Automation adapter"
)


_logger = logging.getLogger("oktimas.ai_business_automation")


def is_ai_business_automation_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_BUSINESS_AUTOMATION_AVAILABLE


def ai_business_automation_memory_add(text: str, namespace: str = "ai_business_automation") -> str:
    """Store a note in the OKTIMAS memory layer under the AI-Business-Automation namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_business_automation_memory_search(query: str, namespace: str = "ai_business_automation", k: int = 3) -> list:
    """Search OKTIMAS memory for AI-Business-Automation notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_business_automation_get_info() -> dict:
    """Return AI-Business-Automation integration info for discovery/registry."""
    return {
        "name": "AI-Business-Automation",
        "repo": "https://github.com/danish08654/ai-business-automation-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_BUSINESS_AUTOMATION_AVAILABLE,
        "load_error": _AI_BUSINESS_AUTOMATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_business_automation_available",
            "ai_business_automation_memory_add",
            "ai_business_automation_memory_search",
        ],
    }


__all__ = [
    "is_ai_business_automation_available",
    "ai_business_automation_memory_add",
    "ai_business_automation_memory_search",
    "ai_business_automation_get_info",
]

if _AI_BUSINESS_AUTOMATION_AVAILABLE:
    _logger.info("AI-Business-Automation adapter configured")
else:
    _logger.debug("AI-Business-Automation adapter not configured")
