"""OpenSignLabs/OpenSign integration for OKTIMAS.

OpenSignLabs/OpenSign (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensignlabs/opensign

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSIGNLABS_OPENSIGN_URL',)
_OPENSIGNLABS_OPENSIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSIGNLABS_OPENSIGN_ENDPOINT = _val
        break
_OPENSIGNLABS_OPENSIGN_AVAILABLE = bool(_OPENSIGNLABS_OPENSIGN_ENDPOINT)
_OPENSIGNLABS_OPENSIGN_IMPORT_ERROR = None if _OPENSIGNLABS_OPENSIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSignLabs/OpenSign adapter"
)


_logger = logging.getLogger("oktimas.opensignlabs_opensign")


def is_opensignlabs_opensign_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSIGNLABS_OPENSIGN_AVAILABLE


def opensignlabs_opensign_memory_add(text: str, namespace: str = "opensignlabs_opensign") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSignLabs/OpenSign namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensignlabs_opensign_memory_search(query: str, namespace: str = "opensignlabs_opensign", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSignLabs/OpenSign notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensignlabs_opensign_get_info() -> dict:
    """Return OpenSignLabs/OpenSign integration info for discovery/registry."""
    return {
        "name": "OpenSignLabs/OpenSign",
        "repo": "https://github.com/opensignlabs/opensign",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSIGNLABS_OPENSIGN_AVAILABLE,
        "load_error": _OPENSIGNLABS_OPENSIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensignlabs_opensign_available",
            "opensignlabs_opensign_memory_add",
            "opensignlabs_opensign_memory_search",
        ],
    }


__all__ = [
    "is_opensignlabs_opensign_available",
    "opensignlabs_opensign_memory_add",
    "opensignlabs_opensign_memory_search",
    "opensignlabs_opensign_get_info",
]

if _OPENSIGNLABS_OPENSIGN_AVAILABLE:
    _logger.info("OpenSignLabs/OpenSign adapter configured")
else:
    _logger.debug("OpenSignLabs/OpenSign adapter not configured")
