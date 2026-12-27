"""Agent-Memory-Vault integration for OKTIMAS.

Agent-Memory-Vault (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mcncarl/agent-memory-vault

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENT_MEMORY_VAULT_URL',)
_AGENT_MEMORY_VAULT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENT_MEMORY_VAULT_ENDPOINT = _val
        break
_AGENT_MEMORY_VAULT_AVAILABLE = bool(_AGENT_MEMORY_VAULT_ENDPOINT)
_AGENT_MEMORY_VAULT_IMPORT_ERROR = None if _AGENT_MEMORY_VAULT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agent-Memory-Vault adapter"
)


_logger = logging.getLogger("oktimas.agent_memory_vault")


def is_agent_memory_vault_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENT_MEMORY_VAULT_AVAILABLE


def agent_memory_vault_memory_add(text: str, namespace: str = "agent_memory_vault") -> str:
    """Store a note in the OKTIMAS memory layer under the Agent-Memory-Vault namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agent_memory_vault_memory_search(query: str, namespace: str = "agent_memory_vault", k: int = 3) -> list:
    """Search OKTIMAS memory for Agent-Memory-Vault notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agent_memory_vault_get_info() -> dict:
    """Return Agent-Memory-Vault integration info for discovery/registry."""
    return {
        "name": "Agent-Memory-Vault",
        "repo": "https://github.com/mcncarl/agent-memory-vault",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENT_MEMORY_VAULT_AVAILABLE,
        "load_error": _AGENT_MEMORY_VAULT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agent_memory_vault_available",
            "agent_memory_vault_memory_add",
            "agent_memory_vault_memory_search",
        ],
    }


__all__ = [
    "is_agent_memory_vault_available",
    "agent_memory_vault_memory_add",
    "agent_memory_vault_memory_search",
    "agent_memory_vault_get_info",
]

if _AGENT_MEMORY_VAULT_AVAILABLE:
    _logger.info("Agent-Memory-Vault adapter configured")
else:
    _logger.debug("Agent-Memory-Vault adapter not configured")
