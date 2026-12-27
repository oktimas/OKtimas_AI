"""Auto-claude-code-research-in-sleep integration for OKTIMAS.

Auto-claude-code-research-in-sleep (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wanshuiyin/auto-claude-code-research-in-sleep

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_URL',)
_AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_ENDPOINT = _val
        break
_AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_AVAILABLE = bool(_AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_ENDPOINT)
_AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_IMPORT_ERROR = None if _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Auto-claude-code-research-in-sleep adapter"
)


_logger = logging.getLogger("oktimas.auto_claude_code_research_in_sleep")


def is_auto_claude_code_research_in_sleep_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_AVAILABLE


def auto_claude_code_research_in_sleep_memory_add(text: str, namespace: str = "auto_claude_code_research_in_sleep") -> str:
    """Store a note in the OKTIMAS memory layer under the Auto-claude-code-research-in-sleep namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def auto_claude_code_research_in_sleep_memory_search(query: str, namespace: str = "auto_claude_code_research_in_sleep", k: int = 3) -> list:
    """Search OKTIMAS memory for Auto-claude-code-research-in-sleep notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def auto_claude_code_research_in_sleep_get_info() -> dict:
    """Return Auto-claude-code-research-in-sleep integration info for discovery/registry."""
    return {
        "name": "Auto-claude-code-research-in-sleep",
        "repo": "https://github.com/wanshuiyin/auto-claude-code-research-in-sleep",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_AVAILABLE,
        "load_error": _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_auto_claude_code_research_in_sleep_available",
            "auto_claude_code_research_in_sleep_memory_add",
            "auto_claude_code_research_in_sleep_memory_search",
        ],
    }


__all__ = [
    "is_auto_claude_code_research_in_sleep_available",
    "auto_claude_code_research_in_sleep_memory_add",
    "auto_claude_code_research_in_sleep_memory_search",
    "auto_claude_code_research_in_sleep_get_info",
]

if _AUTO_CLAUDE_CODE_RESEARCH_IN_SLEEP_AVAILABLE:
    _logger.info("Auto-claude-code-research-in-sleep adapter configured")
else:
    _logger.debug("Auto-claude-code-research-in-sleep adapter not configured")
