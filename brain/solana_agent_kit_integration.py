"""Solana Agent Kit integration for OKTIMAS.

Solana Agent Kit (unverified) [488] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sendaifun/solana-agent-kit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOLANA_AGENT_KIT_URL',)
_SOLANA_AGENT_KIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLANA_AGENT_KIT_ENDPOINT = _val
        break
_SOLANA_AGENT_KIT_AVAILABLE = bool(_SOLANA_AGENT_KIT_ENDPOINT)
_SOLANA_AGENT_KIT_IMPORT_ERROR = None if _SOLANA_AGENT_KIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Solana Agent Kit adapter"
)


_logger = logging.getLogger("oktimas.solana_agent_kit")


def is_solana_agent_kit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLANA_AGENT_KIT_AVAILABLE


def solana_agent_kit_memory_add(text: str, namespace: str = "solana_agent_kit") -> str:
    """Store a note in the OKTIMAS memory layer under the Solana Agent Kit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solana_agent_kit_memory_search(query: str, namespace: str = "solana_agent_kit", k: int = 3) -> list:
    """Search OKTIMAS memory for Solana Agent Kit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solana_agent_kit_get_info() -> dict:
    """Return Solana Agent Kit integration info for discovery/registry."""
    return {
        "name": "Solana Agent Kit",
        "repo": "https://github.com/sendaifun/solana-agent-kit",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLANA_AGENT_KIT_AVAILABLE,
        "load_error": _SOLANA_AGENT_KIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solana_agent_kit_available",
            "solana_agent_kit_memory_add",
            "solana_agent_kit_memory_search",
        ],
    }


__all__ = [
    "is_solana_agent_kit_available",
    "solana_agent_kit_memory_add",
    "solana_agent_kit_memory_search",
    "solana_agent_kit_get_info",
]

if _SOLANA_AGENT_KIT_AVAILABLE:
    _logger.info("Solana Agent Kit adapter configured")
else:
    _logger.debug("Solana Agent Kit adapter not configured")
