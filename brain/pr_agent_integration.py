"""pr-agent integration for OKTIMAS.

pr-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/The-PR-Agent/pr-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PR_AGENT_URL',)
_PR_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PR_AGENT_ENDPOINT = _val
        break
_PR_AGENT_AVAILABLE = bool(_PR_AGENT_ENDPOINT)
_PR_AGENT_IMPORT_ERROR = None if _PR_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pr-agent adapter"
)


_logger = logging.getLogger("oktimas.pr_agent")


def is_pr_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PR_AGENT_AVAILABLE


def pr_agent_memory_add(text: str, namespace: str = "pr_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the pr-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pr_agent_memory_search(query: str, namespace: str = "pr_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for pr-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pr_agent_get_info() -> dict:
    """Return pr-agent integration info for discovery/registry."""
    return {
        "name": "pr-agent",
        "repo": "https://github.com/The-PR-Agent/pr-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _PR_AGENT_AVAILABLE,
        "load_error": _PR_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pr_agent_available",
            "pr_agent_memory_add",
            "pr_agent_memory_search",
        ],
    }


__all__ = [
    "is_pr_agent_available",
    "pr_agent_memory_add",
    "pr_agent_memory_search",
    "pr_agent_get_info",
]

if _PR_AGENT_AVAILABLE:
    _logger.info("pr-agent adapter configured")
else:
    _logger.debug("pr-agent adapter not configured")
