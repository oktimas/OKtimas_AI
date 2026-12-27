"""Coinbase AgentKit integration for OKTIMAS.

Coinbase AgentKit (unverified) [485] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coinbase/agentkit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COINBASE_AGENTKIT_URL',)
_COINBASE_AGENTKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COINBASE_AGENTKIT_ENDPOINT = _val
        break
_COINBASE_AGENTKIT_AVAILABLE = bool(_COINBASE_AGENTKIT_ENDPOINT)
_COINBASE_AGENTKIT_IMPORT_ERROR = None if _COINBASE_AGENTKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Coinbase AgentKit adapter"
)


_logger = logging.getLogger("oktimas.coinbase_agentkit")


def is_coinbase_agentkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COINBASE_AGENTKIT_AVAILABLE


def coinbase_agentkit_memory_add(text: str, namespace: str = "coinbase_agentkit") -> str:
    """Store a note in the OKTIMAS memory layer under the Coinbase AgentKit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coinbase_agentkit_memory_search(query: str, namespace: str = "coinbase_agentkit", k: int = 3) -> list:
    """Search OKTIMAS memory for Coinbase AgentKit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coinbase_agentkit_get_info() -> dict:
    """Return Coinbase AgentKit integration info for discovery/registry."""
    return {
        "name": "Coinbase AgentKit",
        "repo": "https://github.com/coinbase/agentkit",
        "license": "unverified",
        "kind": "adapter",
        "available": _COINBASE_AGENTKIT_AVAILABLE,
        "load_error": _COINBASE_AGENTKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coinbase_agentkit_available",
            "coinbase_agentkit_memory_add",
            "coinbase_agentkit_memory_search",
        ],
    }


__all__ = [
    "is_coinbase_agentkit_available",
    "coinbase_agentkit_memory_add",
    "coinbase_agentkit_memory_search",
    "coinbase_agentkit_get_info",
]

if _COINBASE_AGENTKIT_AVAILABLE:
    _logger.info("Coinbase AgentKit adapter configured")
else:
    _logger.debug("Coinbase AgentKit adapter not configured")
