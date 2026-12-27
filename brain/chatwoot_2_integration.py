"""Chatwoot integration for OKTIMAS.

Chatwoot (unverified) [1155] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chatwoot/chatwoot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CHATWOOT_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHATWOOT_2_ENDPOINT = _val
        break
_CHATWOOT_2_AVAILABLE = bool(_CHATWOOT_2_ENDPOINT)
_CHATWOOT_2_IMPORT_ERROR = None if _CHATWOOT_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chatwoot adapter"
)


_logger = logging.getLogger("oktimas.chatwoot_2")


def is_chatwoot_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHATWOOT_2_AVAILABLE


def chatwoot_2_memory_add(text: str, namespace: str = "chatwoot_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Chatwoot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chatwoot_2_memory_search(query: str, namespace: str = "chatwoot_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Chatwoot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chatwoot_2_get_info() -> dict:
    """Return Chatwoot integration info for discovery/registry."""
    return {
        "name": "Chatwoot",
        "repo": "https://github.com/chatwoot/chatwoot",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHATWOOT_2_AVAILABLE,
        "load_error": _CHATWOOT_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chatwoot_2_available",
            "chatwoot_2_memory_add",
            "chatwoot_2_memory_search",
        ],
    }


__all__ = [
    "is_chatwoot_2_available",
    "chatwoot_2_memory_add",
    "chatwoot_2_memory_search",
    "chatwoot_2_get_info",
]

if _CHATWOOT_2_AVAILABLE:
    _logger.info("Chatwoot adapter configured")
else:
    _logger.debug("Chatwoot adapter not configured")
