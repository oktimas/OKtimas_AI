"""viem integration for OKTIMAS.

viem (unverified) [623] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wevm/viem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_VIEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIEM_ENDPOINT = _val
        break
_VIEM_AVAILABLE = bool(_VIEM_ENDPOINT)
_VIEM_IMPORT_ERROR = None if _VIEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the viem adapter"
)


_logger = logging.getLogger("oktimas.viem")


def is_viem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIEM_AVAILABLE


def viem_memory_add(text: str, namespace: str = "viem") -> str:
    """Store a note in the OKTIMAS memory layer under the viem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def viem_memory_search(query: str, namespace: str = "viem", k: int = 3) -> list:
    """Search OKTIMAS memory for viem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def viem_get_info() -> dict:
    """Return viem integration info for discovery/registry."""
    return {
        "name": "viem",
        "repo": "https://github.com/wevm/viem",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIEM_AVAILABLE,
        "load_error": _VIEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_viem_available",
            "viem_memory_add",
            "viem_memory_search",
        ],
    }


__all__ = [
    "is_viem_available",
    "viem_memory_add",
    "viem_memory_search",
    "viem_get_info",
]

if _VIEM_AVAILABLE:
    _logger.info("viem adapter configured")
else:
    _logger.debug("viem adapter not configured")
