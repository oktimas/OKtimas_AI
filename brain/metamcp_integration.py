"""MetaMCP integration for OKTIMAS.

MetaMCP (MIT) [B134] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/metatool-ai/metamcp

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('METAMCP_URL',)
_METAMCP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _METAMCP_ENDPOINT = _val
        break
_METAMCP_AVAILABLE = bool(_METAMCP_ENDPOINT)
_METAMCP_IMPORT_ERROR = None if _METAMCP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MetaMCP adapter"
)


_logger = logging.getLogger("oktimas.metamcp")


def is_metamcp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _METAMCP_AVAILABLE


def metamcp_memory_add(text: str, namespace: str = "metamcp") -> str:
    """Store a note in the OKTIMAS memory layer under the MetaMCP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def metamcp_memory_search(query: str, namespace: str = "metamcp", k: int = 3) -> list:
    """Search OKTIMAS memory for MetaMCP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def metamcp_get_info() -> dict:
    """Return MetaMCP integration info for discovery/registry."""
    return {
        "name": "MetaMCP",
        "repo": "https://github.com/metatool-ai/metamcp",
        "license": "MIT",
        "kind": "adapter",
        "available": _METAMCP_AVAILABLE,
        "load_error": _METAMCP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_metamcp_available",
            "metamcp_memory_add",
            "metamcp_memory_search",
        ],
    }


__all__ = [
    "is_metamcp_available",
    "metamcp_memory_add",
    "metamcp_memory_search",
    "metamcp_get_info",
]

if _METAMCP_AVAILABLE:
    _logger.info("MetaMCP adapter configured")
else:
    _logger.debug("MetaMCP adapter not configured")
