"""ACT integration for OKTIMAS.

ACT (unverified) [515] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tonyzhaozh/act

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACT_URL',)
_ACT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACT_ENDPOINT = _val
        break
_ACT_AVAILABLE = bool(_ACT_ENDPOINT)
_ACT_IMPORT_ERROR = None if _ACT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ACT adapter"
)


_logger = logging.getLogger("oktimas.act")


def is_act_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACT_AVAILABLE


def act_memory_add(text: str, namespace: str = "act") -> str:
    """Store a note in the OKTIMAS memory layer under the ACT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def act_memory_search(query: str, namespace: str = "act", k: int = 3) -> list:
    """Search OKTIMAS memory for ACT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def act_get_info() -> dict:
    """Return ACT integration info for discovery/registry."""
    return {
        "name": "ACT",
        "repo": "https://github.com/tonyzhaozh/act",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACT_AVAILABLE,
        "load_error": _ACT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_act_available",
            "act_memory_add",
            "act_memory_search",
        ],
    }


__all__ = [
    "is_act_available",
    "act_memory_add",
    "act_memory_search",
    "act_get_info",
]

if _ACT_AVAILABLE:
    _logger.info("ACT adapter configured")
else:
    _logger.debug("ACT adapter not configured")
