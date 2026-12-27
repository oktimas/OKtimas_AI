"""redbooth/planning-poker integration for OKTIMAS.

redbooth/planning-poker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/redbooth/planning-poker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REDBOOTH_PLANNING_POKER_URL',)
_REDBOOTH_PLANNING_POKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REDBOOTH_PLANNING_POKER_ENDPOINT = _val
        break
_REDBOOTH_PLANNING_POKER_AVAILABLE = bool(_REDBOOTH_PLANNING_POKER_ENDPOINT)
_REDBOOTH_PLANNING_POKER_IMPORT_ERROR = None if _REDBOOTH_PLANNING_POKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the redbooth/planning-poker adapter"
)


_logger = logging.getLogger("oktimas.redbooth_planning_poker")


def is_redbooth_planning_poker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REDBOOTH_PLANNING_POKER_AVAILABLE


def redbooth_planning_poker_memory_add(text: str, namespace: str = "redbooth_planning_poker") -> str:
    """Store a note in the OKTIMAS memory layer under the redbooth/planning-poker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def redbooth_planning_poker_memory_search(query: str, namespace: str = "redbooth_planning_poker", k: int = 3) -> list:
    """Search OKTIMAS memory for redbooth/planning-poker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def redbooth_planning_poker_get_info() -> dict:
    """Return redbooth/planning-poker integration info for discovery/registry."""
    return {
        "name": "redbooth/planning-poker",
        "repo": "https://github.com/redbooth/planning-poker",
        "license": "unverified",
        "kind": "adapter",
        "available": _REDBOOTH_PLANNING_POKER_AVAILABLE,
        "load_error": _REDBOOTH_PLANNING_POKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_redbooth_planning_poker_available",
            "redbooth_planning_poker_memory_add",
            "redbooth_planning_poker_memory_search",
        ],
    }


__all__ = [
    "is_redbooth_planning_poker_available",
    "redbooth_planning_poker_memory_add",
    "redbooth_planning_poker_memory_search",
    "redbooth_planning_poker_get_info",
]

if _REDBOOTH_PLANNING_POKER_AVAILABLE:
    _logger.info("redbooth/planning-poker adapter configured")
else:
    _logger.debug("redbooth/planning-poker adapter not configured")
