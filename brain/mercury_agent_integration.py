"""mercury-agent integration for OKTIMAS.

mercury-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cosmicstack-labs/mercury-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MERCURY_AGENT_URL',)
_MERCURY_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MERCURY_AGENT_ENDPOINT = _val
        break
_MERCURY_AGENT_AVAILABLE = bool(_MERCURY_AGENT_ENDPOINT)
_MERCURY_AGENT_IMPORT_ERROR = None if _MERCURY_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mercury-agent adapter"
)


_logger = logging.getLogger("oktimas.mercury_agent")


def is_mercury_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MERCURY_AGENT_AVAILABLE


def mercury_agent_memory_add(text: str, namespace: str = "mercury_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the mercury-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mercury_agent_memory_search(query: str, namespace: str = "mercury_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for mercury-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mercury_agent_get_info() -> dict:
    """Return mercury-agent integration info for discovery/registry."""
    return {
        "name": "mercury-agent",
        "repo": "https://github.com/cosmicstack-labs/mercury-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _MERCURY_AGENT_AVAILABLE,
        "load_error": _MERCURY_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mercury_agent_available",
            "mercury_agent_memory_add",
            "mercury_agent_memory_search",
        ],
    }


__all__ = [
    "is_mercury_agent_available",
    "mercury_agent_memory_add",
    "mercury_agent_memory_search",
    "mercury_agent_get_info",
]

if _MERCURY_AGENT_AVAILABLE:
    _logger.info("mercury-agent adapter configured")
else:
    _logger.debug("mercury-agent adapter not configured")
