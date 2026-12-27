"""CowAgent integration for OKTIMAS.

CowAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zhayujie/cowagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COWAGENT_URL',)
_COWAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COWAGENT_ENDPOINT = _val
        break
_COWAGENT_AVAILABLE = bool(_COWAGENT_ENDPOINT)
_COWAGENT_IMPORT_ERROR = None if _COWAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CowAgent adapter"
)


_logger = logging.getLogger("oktimas.cowagent")


def is_cowagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COWAGENT_AVAILABLE


def cowagent_memory_add(text: str, namespace: str = "cowagent") -> str:
    """Store a note in the OKTIMAS memory layer under the CowAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cowagent_memory_search(query: str, namespace: str = "cowagent", k: int = 3) -> list:
    """Search OKTIMAS memory for CowAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cowagent_get_info() -> dict:
    """Return CowAgent integration info for discovery/registry."""
    return {
        "name": "CowAgent",
        "repo": "https://github.com/zhayujie/cowagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _COWAGENT_AVAILABLE,
        "load_error": _COWAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cowagent_available",
            "cowagent_memory_add",
            "cowagent_memory_search",
        ],
    }


__all__ = [
    "is_cowagent_available",
    "cowagent_memory_add",
    "cowagent_memory_search",
    "cowagent_get_info",
]

if _COWAGENT_AVAILABLE:
    _logger.info("CowAgent adapter configured")
else:
    _logger.debug("CowAgent adapter not configured")
