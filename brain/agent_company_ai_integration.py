"""agent-company-ai integration for OKTIMAS.

agent-company-ai (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gobeyondfj-cmd/agent-company-ai

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_COMPANY_AI_URL',)
_AGENT_COMPANY_AI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_COMPANY_AI_ENDPOINT = _val
        break
_AGENT_COMPANY_AI_AVAILABLE = bool(_AGENT_COMPANY_AI_ENDPOINT)
_AGENT_COMPANY_AI_IMPORT_ERROR = None if _AGENT_COMPANY_AI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agent-company-ai adapter"
)


_logger = logging.getLogger("oktimas.agent_company_ai")


def is_agent_company_ai_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_COMPANY_AI_AVAILABLE


def agent_company_ai_memory_add(text: str, namespace: str = "agent_company_ai") -> str:
    """Store a note in the OKTIMAS memory layer under the agent-company-ai namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_company_ai_memory_search(query: str, namespace: str = "agent_company_ai", k: int = 3) -> list:
    """Search OKTIMAS memory for agent-company-ai notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_company_ai_get_info() -> dict:
    """Return agent-company-ai integration info for discovery/registry."""
    return {
        "name": "agent-company-ai",
        "repo": "https://github.com/gobeyondfj-cmd/agent-company-ai",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_COMPANY_AI_AVAILABLE,
        "load_error": _AGENT_COMPANY_AI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_company_ai_available",
            "agent_company_ai_memory_add",
            "agent_company_ai_memory_search",
        ],
    }


__all__ = [
    "is_agent_company_ai_available",
    "agent_company_ai_memory_add",
    "agent_company_ai_memory_search",
    "agent_company_ai_get_info",
]

if _AGENT_COMPANY_AI_AVAILABLE:
    _logger.info("agent-company-ai adapter configured")
else:
    _logger.debug("agent-company-ai adapter not configured")
