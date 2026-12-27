"""AGENTS.md integration for OKTIMAS.

AGENTS.md (unverified) [624] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentsmd/agents.md

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTS_MD_URL',)
_AGENTS_MD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTS_MD_ENDPOINT = _val
        break
_AGENTS_MD_AVAILABLE = bool(_AGENTS_MD_ENDPOINT)
_AGENTS_MD_IMPORT_ERROR = None if _AGENTS_MD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AGENTS.md adapter"
)


_logger = logging.getLogger("oktimas.agents_md")


def is_agents_md_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTS_MD_AVAILABLE


def agents_md_memory_add(text: str, namespace: str = "agents_md") -> str:
    """Store a note in the OKTIMAS memory layer under the AGENTS.md namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_md_memory_search(query: str, namespace: str = "agents_md", k: int = 3) -> list:
    """Search OKTIMAS memory for AGENTS.md notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_md_get_info() -> dict:
    """Return AGENTS.md integration info for discovery/registry."""
    return {
        "name": "AGENTS.md",
        "repo": "https://github.com/agentsmd/agents.md",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTS_MD_AVAILABLE,
        "load_error": _AGENTS_MD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agents_md_available",
            "agents_md_memory_add",
            "agents_md_memory_search",
        ],
    }


__all__ = [
    "is_agents_md_available",
    "agents_md_memory_add",
    "agents_md_memory_search",
    "agents_md_get_info",
]

if _AGENTS_MD_AVAILABLE:
    _logger.info("AGENTS.md adapter configured")
else:
    _logger.debug("AGENTS.md adapter not configured")
