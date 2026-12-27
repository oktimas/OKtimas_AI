"""allowebs/sprint-poker integration for OKTIMAS.

allowebs/sprint-poker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allowebs/sprint-poker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALLOWEBS_SPRINT_POKER_URL',)
_ALLOWEBS_SPRINT_POKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALLOWEBS_SPRINT_POKER_ENDPOINT = _val
        break
_ALLOWEBS_SPRINT_POKER_AVAILABLE = bool(_ALLOWEBS_SPRINT_POKER_ENDPOINT)
_ALLOWEBS_SPRINT_POKER_IMPORT_ERROR = None if _ALLOWEBS_SPRINT_POKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the allowebs/sprint-poker adapter"
)


_logger = logging.getLogger("oktimas.allowebs_sprint_poker")


def is_allowebs_sprint_poker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALLOWEBS_SPRINT_POKER_AVAILABLE


def allowebs_sprint_poker_memory_add(text: str, namespace: str = "allowebs_sprint_poker") -> str:
    """Store a note in the OKTIMAS memory layer under the allowebs/sprint-poker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def allowebs_sprint_poker_memory_search(query: str, namespace: str = "allowebs_sprint_poker", k: int = 3) -> list:
    """Search OKTIMAS memory for allowebs/sprint-poker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def allowebs_sprint_poker_get_info() -> dict:
    """Return allowebs/sprint-poker integration info for discovery/registry."""
    return {
        "name": "allowebs/sprint-poker",
        "repo": "https://github.com/allowebs/sprint-poker",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALLOWEBS_SPRINT_POKER_AVAILABLE,
        "load_error": _ALLOWEBS_SPRINT_POKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_allowebs_sprint_poker_available",
            "allowebs_sprint_poker_memory_add",
            "allowebs_sprint_poker_memory_search",
        ],
    }


__all__ = [
    "is_allowebs_sprint_poker_available",
    "allowebs_sprint_poker_memory_add",
    "allowebs_sprint_poker_memory_search",
    "allowebs_sprint_poker_get_info",
]

if _ALLOWEBS_SPRINT_POKER_AVAILABLE:
    _logger.info("allowebs/sprint-poker adapter configured")
else:
    _logger.debug("allowebs/sprint-poker adapter not configured")
