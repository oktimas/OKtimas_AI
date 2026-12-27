"""cloudflared integration for OKTIMAS.

cloudflared (unverified) [273] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/cloudflared

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOUDFLARED_URL',)
_CLOUDFLARED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOUDFLARED_ENDPOINT = _val
        break
_CLOUDFLARED_AVAILABLE = bool(_CLOUDFLARED_ENDPOINT)
_CLOUDFLARED_IMPORT_ERROR = None if _CLOUDFLARED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cloudflared adapter"
)


_logger = logging.getLogger("oktimas.cloudflared")


def is_cloudflared_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOUDFLARED_AVAILABLE


def cloudflared_memory_add(text: str, namespace: str = "cloudflared") -> str:
    """Store a note in the OKTIMAS memory layer under the cloudflared namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloudflared_memory_search(query: str, namespace: str = "cloudflared", k: int = 3) -> list:
    """Search OKTIMAS memory for cloudflared notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloudflared_get_info() -> dict:
    """Return cloudflared integration info for discovery/registry."""
    return {
        "name": "cloudflared",
        "repo": "https://github.com/cloudflare/cloudflared",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOUDFLARED_AVAILABLE,
        "load_error": _CLOUDFLARED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloudflared_available",
            "cloudflared_memory_add",
            "cloudflared_memory_search",
        ],
    }


__all__ = [
    "is_cloudflared_available",
    "cloudflared_memory_add",
    "cloudflared_memory_search",
    "cloudflared_get_info",
]

if _CLOUDFLARED_AVAILABLE:
    _logger.info("cloudflared adapter configured")
else:
    _logger.debug("cloudflared adapter not configured")
