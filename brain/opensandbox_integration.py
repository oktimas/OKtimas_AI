"""OpenSandbox integration for OKTIMAS.

OpenSandbox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opensandbox-group/opensandbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENSANDBOX_URL',)
_OPENSANDBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENSANDBOX_ENDPOINT = _val
        break
_OPENSANDBOX_AVAILABLE = bool(_OPENSANDBOX_ENDPOINT)
_OPENSANDBOX_IMPORT_ERROR = None if _OPENSANDBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenSandbox adapter"
)


_logger = logging.getLogger("oktimas.opensandbox")


def is_opensandbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENSANDBOX_AVAILABLE


def opensandbox_memory_add(text: str, namespace: str = "opensandbox") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenSandbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opensandbox_memory_search(query: str, namespace: str = "opensandbox", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenSandbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opensandbox_get_info() -> dict:
    """Return OpenSandbox integration info for discovery/registry."""
    return {
        "name": "OpenSandbox",
        "repo": "https://github.com/opensandbox-group/opensandbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENSANDBOX_AVAILABLE,
        "load_error": _OPENSANDBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opensandbox_available",
            "opensandbox_memory_add",
            "opensandbox_memory_search",
        ],
    }


__all__ = [
    "is_opensandbox_available",
    "opensandbox_memory_add",
    "opensandbox_memory_search",
    "opensandbox_get_info",
]

if _OPENSANDBOX_AVAILABLE:
    _logger.info("OpenSandbox adapter configured")
else:
    _logger.debug("OpenSandbox adapter not configured")
