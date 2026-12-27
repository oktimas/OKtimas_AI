"""Chainlink integration for OKTIMAS.

Chainlink (unverified) [626] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smartcontractkit/chainlink

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CHAINLINK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHAINLINK_ENDPOINT = _val
        break
_CHAINLINK_AVAILABLE = bool(_CHAINLINK_ENDPOINT)
_CHAINLINK_IMPORT_ERROR = None if _CHAINLINK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Chainlink adapter"
)


_logger = logging.getLogger("oktimas.chainlink")


def is_chainlink_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHAINLINK_AVAILABLE


def chainlink_memory_add(text: str, namespace: str = "chainlink") -> str:
    """Store a note in the OKTIMAS memory layer under the Chainlink namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chainlink_memory_search(query: str, namespace: str = "chainlink", k: int = 3) -> list:
    """Search OKTIMAS memory for Chainlink notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chainlink_get_info() -> dict:
    """Return Chainlink integration info for discovery/registry."""
    return {
        "name": "Chainlink",
        "repo": "https://github.com/smartcontractkit/chainlink",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHAINLINK_AVAILABLE,
        "load_error": _CHAINLINK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chainlink_available",
            "chainlink_memory_add",
            "chainlink_memory_search",
        ],
    }


__all__ = [
    "is_chainlink_available",
    "chainlink_memory_add",
    "chainlink_memory_search",
    "chainlink_get_info",
]

if _CHAINLINK_AVAILABLE:
    _logger.info("Chainlink adapter configured")
else:
    _logger.debug("Chainlink adapter not configured")
