"""containerd integration for OKTIMAS.

containerd (unverified) [380] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/containerd/containerd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONTAINERD_URL',)
_CONTAINERD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTAINERD_ENDPOINT = _val
        break
_CONTAINERD_AVAILABLE = bool(_CONTAINERD_ENDPOINT)
_CONTAINERD_IMPORT_ERROR = None if _CONTAINERD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the containerd adapter"
)


_logger = logging.getLogger("oktimas.containerd")


def is_containerd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTAINERD_AVAILABLE


def containerd_memory_add(text: str, namespace: str = "containerd") -> str:
    """Store a note in the OKTIMAS memory layer under the containerd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def containerd_memory_search(query: str, namespace: str = "containerd", k: int = 3) -> list:
    """Search OKTIMAS memory for containerd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def containerd_get_info() -> dict:
    """Return containerd integration info for discovery/registry."""
    return {
        "name": "containerd",
        "repo": "https://github.com/containerd/containerd",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTAINERD_AVAILABLE,
        "load_error": _CONTAINERD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_containerd_available",
            "containerd_memory_add",
            "containerd_memory_search",
        ],
    }


__all__ = [
    "is_containerd_available",
    "containerd_memory_add",
    "containerd_memory_search",
    "containerd_get_info",
]

if _CONTAINERD_AVAILABLE:
    _logger.info("containerd adapter configured")
else:
    _logger.debug("containerd adapter not configured")
