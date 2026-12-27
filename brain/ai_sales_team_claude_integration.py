"""ai-sales-team-claude integration for OKTIMAS.

ai-sales-team-claude (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zubair-trabzada/ai-sales-team-claude

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_SALES_TEAM_CLAUDE_URL',)
_AI_SALES_TEAM_CLAUDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_SALES_TEAM_CLAUDE_ENDPOINT = _val
        break
_AI_SALES_TEAM_CLAUDE_AVAILABLE = bool(_AI_SALES_TEAM_CLAUDE_ENDPOINT)
_AI_SALES_TEAM_CLAUDE_IMPORT_ERROR = None if _AI_SALES_TEAM_CLAUDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-sales-team-claude adapter"
)


_logger = logging.getLogger("oktimas.ai_sales_team_claude")


def is_ai_sales_team_claude_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_SALES_TEAM_CLAUDE_AVAILABLE


def ai_sales_team_claude_memory_add(text: str, namespace: str = "ai_sales_team_claude") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-sales-team-claude namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_sales_team_claude_memory_search(query: str, namespace: str = "ai_sales_team_claude", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-sales-team-claude notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_sales_team_claude_get_info() -> dict:
    """Return ai-sales-team-claude integration info for discovery/registry."""
    return {
        "name": "ai-sales-team-claude",
        "repo": "https://github.com/zubair-trabzada/ai-sales-team-claude",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_SALES_TEAM_CLAUDE_AVAILABLE,
        "load_error": _AI_SALES_TEAM_CLAUDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_sales_team_claude_available",
            "ai_sales_team_claude_memory_add",
            "ai_sales_team_claude_memory_search",
        ],
    }


__all__ = [
    "is_ai_sales_team_claude_available",
    "ai_sales_team_claude_memory_add",
    "ai_sales_team_claude_memory_search",
    "ai_sales_team_claude_get_info",
]

if _AI_SALES_TEAM_CLAUDE_AVAILABLE:
    _logger.info("ai-sales-team-claude adapter configured")
else:
    _logger.debug("ai-sales-team-claude adapter not configured")
