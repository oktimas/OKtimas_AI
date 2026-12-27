"""OpenSign integration for OKTIMAS.

OpenSign (unverified) [646] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenSignLabs/OpenSign

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENSIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSIGN_ENDPOINT = _val
        break
_OPENSIGN_AVAILABLE = bool(_OPENSIGN_ENDPOINT)
_OPENSIGN_IMPORT_ERROR = None if _OPENSIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSign adapter"
)


_logger = logging.getLogger("oktimas.opensign")


def is_opensign_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSIGN_AVAILABLE


def opensign_memory_add(text: str, namespace: str = "opensign") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSign namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensign_memory_search(query: str, namespace: str = "opensign", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSign notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensign_get_info() -> dict:
    """Return OpenSign integration info for discovery/registry."""
    return {
        "name": "OpenSign",
        "repo": "https://github.com/OpenSignLabs/OpenSign",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSIGN_AVAILABLE,
        "load_error": _OPENSIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensign_available",
            "opensign_memory_add",
            "opensign_memory_search",
        ],
    }


__all__ = [
    "is_opensign_available",
    "opensign_memory_add",
    "opensign_memory_search",
    "opensign_get_info",
]

if _OPENSIGN_AVAILABLE:
    _logger.info("OpenSign adapter configured")
else:
    _logger.debug("OpenSign adapter not configured")
