"""Evolving-Agents integration for OKTIMAS.

Evolving-Agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EvolvingAgentsLabs/evolving-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVOLVING_AGENTS_URL',)
_EVOLVING_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVOLVING_AGENTS_ENDPOINT = _val
        break
_EVOLVING_AGENTS_AVAILABLE = bool(_EVOLVING_AGENTS_ENDPOINT)
_EVOLVING_AGENTS_IMPORT_ERROR = None if _EVOLVING_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Evolving-Agents adapter"
)


_logger = logging.getLogger("oktimas.evolving_agents")


def is_evolving_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVOLVING_AGENTS_AVAILABLE


def evolving_agents_memory_add(text: str, namespace: str = "evolving_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Evolving-Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evolving_agents_memory_search(query: str, namespace: str = "evolving_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Evolving-Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evolving_agents_get_info() -> dict:
    """Return Evolving-Agents integration info for discovery/registry."""
    return {
        "name": "Evolving-Agents",
        "repo": "https://github.com/EvolvingAgentsLabs/evolving-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _EVOLVING_AGENTS_AVAILABLE,
        "load_error": _EVOLVING_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evolving_agents_available",
            "evolving_agents_memory_add",
            "evolving_agents_memory_search",
        ],
    }


__all__ = [
    "is_evolving_agents_available",
    "evolving_agents_memory_add",
    "evolving_agents_memory_search",
    "evolving_agents_get_info",
]

if _EVOLVING_AGENTS_AVAILABLE:
    _logger.info("Evolving-Agents adapter configured")
else:
    _logger.debug("Evolving-Agents adapter not configured")
