"""agents.md integration for OKTIMAS.

agents.md (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentsmd/agents.md

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTSMD_AGENTS_MD_URL',)
_AGENTSMD_AGENTS_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTSMD_AGENTS_MD_ENDPOINT = _val
        break
_AGENTSMD_AGENTS_MD_AVAILABLE = bool(_AGENTSMD_AGENTS_MD_ENDPOINT)
_AGENTSMD_AGENTS_MD_IMPORT_ERROR = None if _AGENTSMD_AGENTS_MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agents.md adapter"
)


_logger = logging.getLogger("oktimas.agentsmd_agents_md")


def is_agentsmd_agents_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTSMD_AGENTS_MD_AVAILABLE


def agentsmd_agents_md_memory_add(text: str, namespace: str = "agentsmd_agents_md") -> str:
    """Store a note in the OKTIMAS memory layer under the agents.md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentsmd_agents_md_memory_search(query: str, namespace: str = "agentsmd_agents_md", k: int = 3) -> list:
    """Search OKTIMAS memory for agents.md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentsmd_agents_md_get_info() -> dict:
    """Return agents.md integration info for discovery/registry."""
    return {
        "name": "agents.md",
        "repo": "https://github.com/agentsmd/agents.md",
        "license": "MIT",
        "kind": "adapter",
        "available": _AGENTSMD_AGENTS_MD_AVAILABLE,
        "load_error": _AGENTSMD_AGENTS_MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentsmd_agents_md_available",
            "agentsmd_agents_md_memory_add",
            "agentsmd_agents_md_memory_search",
        ],
    }


__all__ = [
    "is_agentsmd_agents_md_available",
    "agentsmd_agents_md_memory_add",
    "agentsmd_agents_md_memory_search",
    "agentsmd_agents_md_get_info",
]

if _AGENTSMD_AGENTS_MD_AVAILABLE:
    _logger.info("agents.md adapter configured")
else:
    _logger.debug("agents.md adapter not configured")
