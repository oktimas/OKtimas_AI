"""agents-towards-production integration for OKTIMAS.

agents-towards-production (unverified) [1523] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NirDiamant/agents-towards-production

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AGENTS_TOWARDS_PRODUCTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTS_TOWARDS_PRODUCTION_ENDPOINT = _val
        break
_AGENTS_TOWARDS_PRODUCTION_AVAILABLE = bool(_AGENTS_TOWARDS_PRODUCTION_ENDPOINT)
_AGENTS_TOWARDS_PRODUCTION_IMPORT_ERROR = None if _AGENTS_TOWARDS_PRODUCTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agents-towards-production adapter"
)


_logger = logging.getLogger("oktimas.agents_towards_production")


def is_agents_towards_production_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTS_TOWARDS_PRODUCTION_AVAILABLE


def agents_towards_production_memory_add(text: str, namespace: str = "agents_towards_production") -> str:
    """Store a note in the OKTIMAS memory layer under the agents-towards-production namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agents_towards_production_memory_search(query: str, namespace: str = "agents_towards_production", k: int = 3) -> list:
    """Search OKTIMAS memory for agents-towards-production notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agents_towards_production_get_info() -> dict:
    """Return agents-towards-production integration info for discovery/registry."""
    return {
        "name": "agents-towards-production",
        "repo": "https://github.com/NirDiamant/agents-towards-production",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTS_TOWARDS_PRODUCTION_AVAILABLE,
        "load_error": _AGENTS_TOWARDS_PRODUCTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agents_towards_production_available",
            "agents_towards_production_memory_add",
            "agents_towards_production_memory_search",
        ],
    }


__all__ = [
    "is_agents_towards_production_available",
    "agents_towards_production_memory_add",
    "agents_towards_production_memory_search",
    "agents_towards_production_get_info",
]

if _AGENTS_TOWARDS_PRODUCTION_AVAILABLE:
    _logger.info("agents-towards-production adapter configured")
else:
    _logger.debug("agents-towards-production adapter not configured")
