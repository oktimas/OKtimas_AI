"""github-agent integration for OKTIMAS.

github-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/LMSystems-ai/Github-Agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GITHUB_AGENT_URL',)
_GITHUB_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GITHUB_AGENT_ENDPOINT = _val
        break
_GITHUB_AGENT_AVAILABLE = bool(_GITHUB_AGENT_ENDPOINT)
_GITHUB_AGENT_IMPORT_ERROR = None if _GITHUB_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the github-agent adapter"
)


_logger = logging.getLogger("oktimas.github_agent")


def is_github_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GITHUB_AGENT_AVAILABLE


def github_agent_memory_add(text: str, namespace: str = "github_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the github-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def github_agent_memory_search(query: str, namespace: str = "github_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for github-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def github_agent_get_info() -> dict:
    """Return github-agent integration info for discovery/registry."""
    return {
        "name": "github-agent",
        "repo": "https://github.com/LMSystems-ai/Github-Agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _GITHUB_AGENT_AVAILABLE,
        "load_error": _GITHUB_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_github_agent_available",
            "github_agent_memory_add",
            "github_agent_memory_search",
        ],
    }


__all__ = [
    "is_github_agent_available",
    "github_agent_memory_add",
    "github_agent_memory_search",
    "github_agent_get_info",
]

if _GITHUB_AGENT_AVAILABLE:
    _logger.info("github-agent adapter configured")
else:
    _logger.debug("github-agent adapter not configured")
