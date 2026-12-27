"""agentiker-plan-follow integration for OKTIMAS.

agentiker-plan-follow (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ivrz-da/agentiker-plan-follow

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTIKER_PLAN_FOLLOW_URL',)
_AGENTIKER_PLAN_FOLLOW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTIKER_PLAN_FOLLOW_ENDPOINT = _val
        break
_AGENTIKER_PLAN_FOLLOW_AVAILABLE = bool(_AGENTIKER_PLAN_FOLLOW_ENDPOINT)
_AGENTIKER_PLAN_FOLLOW_IMPORT_ERROR = None if _AGENTIKER_PLAN_FOLLOW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentiker-plan-follow adapter"
)


_logger = logging.getLogger("oktimas.agentiker_plan_follow")


def is_agentiker_plan_follow_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTIKER_PLAN_FOLLOW_AVAILABLE


def agentiker_plan_follow_memory_add(text: str, namespace: str = "agentiker_plan_follow") -> str:
    """Store a note in the OKTIMAS memory layer under the agentiker-plan-follow namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentiker_plan_follow_memory_search(query: str, namespace: str = "agentiker_plan_follow", k: int = 3) -> list:
    """Search OKTIMAS memory for agentiker-plan-follow notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentiker_plan_follow_get_info() -> dict:
    """Return agentiker-plan-follow integration info for discovery/registry."""
    return {
        "name": "agentiker-plan-follow",
        "repo": "https://github.com/ivrz-da/agentiker-plan-follow",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTIKER_PLAN_FOLLOW_AVAILABLE,
        "load_error": _AGENTIKER_PLAN_FOLLOW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentiker_plan_follow_available",
            "agentiker_plan_follow_memory_add",
            "agentiker_plan_follow_memory_search",
        ],
    }


__all__ = [
    "is_agentiker_plan_follow_available",
    "agentiker_plan_follow_memory_add",
    "agentiker_plan_follow_memory_search",
    "agentiker_plan_follow_get_info",
]

if _AGENTIKER_PLAN_FOLLOW_AVAILABLE:
    _logger.info("agentiker-plan-follow adapter configured")
else:
    _logger.debug("agentiker-plan-follow adapter not configured")
