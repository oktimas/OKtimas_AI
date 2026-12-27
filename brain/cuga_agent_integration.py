"""cuga-agent integration for OKTIMAS.

cuga-agent (Apache-2.0) [142] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cuga-project/cuga-agent

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUGA_AGENT_URL',)
_CUGA_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUGA_AGENT_ENDPOINT = _val
        break
_CUGA_AGENT_AVAILABLE = bool(_CUGA_AGENT_ENDPOINT)
_CUGA_AGENT_IMPORT_ERROR = None if _CUGA_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cuga-agent adapter"
)


_logger = logging.getLogger("oktimas.cuga_agent")


def is_cuga_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUGA_AGENT_AVAILABLE


def cuga_agent_memory_add(text: str, namespace: str = "cuga_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the cuga-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cuga_agent_memory_search(query: str, namespace: str = "cuga_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for cuga-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cuga_agent_get_info() -> dict:
    """Return cuga-agent integration info for discovery/registry."""
    return {
        "name": "cuga-agent",
        "repo": "https://github.com/cuga-project/cuga-agent",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _CUGA_AGENT_AVAILABLE,
        "load_error": _CUGA_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cuga_agent_available",
            "cuga_agent_memory_add",
            "cuga_agent_memory_search",
        ],
    }


__all__ = [
    "is_cuga_agent_available",
    "cuga_agent_memory_add",
    "cuga_agent_memory_search",
    "cuga_agent_get_info",
]

if _CUGA_AGENT_AVAILABLE:
    _logger.info("cuga-agent adapter configured")
else:
    _logger.debug("cuga-agent adapter not configured")
