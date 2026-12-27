"""prime-agent integration for OKTIMAS.

prime-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PrimeIntellect-ai/prime-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PRIME_AGENT_URL',)
_PRIME_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PRIME_AGENT_ENDPOINT = _val
        break
_PRIME_AGENT_AVAILABLE = bool(_PRIME_AGENT_ENDPOINT)
_PRIME_AGENT_IMPORT_ERROR = None if _PRIME_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the prime-agent adapter"
)


_logger = logging.getLogger("oktimas.prime_agent")


def is_prime_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PRIME_AGENT_AVAILABLE


def prime_agent_memory_add(text: str, namespace: str = "prime_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the prime-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def prime_agent_memory_search(query: str, namespace: str = "prime_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for prime-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def prime_agent_get_info() -> dict:
    """Return prime-agent integration info for discovery/registry."""
    return {
        "name": "prime-agent",
        "repo": "https://github.com/PrimeIntellect-ai/prime-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _PRIME_AGENT_AVAILABLE,
        "load_error": _PRIME_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_prime_agent_available",
            "prime_agent_memory_add",
            "prime_agent_memory_search",
        ],
    }


__all__ = [
    "is_prime_agent_available",
    "prime_agent_memory_add",
    "prime_agent_memory_search",
    "prime_agent_get_info",
]

if _PRIME_AGENT_AVAILABLE:
    _logger.info("prime-agent adapter configured")
else:
    _logger.debug("prime-agent adapter not configured")
