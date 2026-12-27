"""K3 integration for OKTIMAS.

K3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FareedKhan-dev/kimi-k3-in-c

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('K3_URL',)
_K3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _K3_ENDPOINT = _val
        break
_K3_AVAILABLE = bool(_K3_ENDPOINT)
_K3_IMPORT_ERROR = None if _K3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the K3 adapter"
)


_logger = logging.getLogger("oktimas.k3")


def is_k3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _K3_AVAILABLE


def k3_memory_add(text: str, namespace: str = "k3") -> str:
    """Store a note in the OKTIMAS memory layer under the K3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def k3_memory_search(query: str, namespace: str = "k3", k: int = 3) -> list:
    """Search OKTIMAS memory for K3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def k3_get_info() -> dict:
    """Return K3 integration info for discovery/registry."""
    return {
        "name": "K3",
        "repo": "https://github.com/FareedKhan-dev/kimi-k3-in-c",
        "license": "unverified",
        "kind": "adapter",
        "available": _K3_AVAILABLE,
        "load_error": _K3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_k3_available",
            "k3_memory_add",
            "k3_memory_search",
        ],
    }


__all__ = [
    "is_k3_available",
    "k3_memory_add",
    "k3_memory_search",
    "k3_get_info",
]

if _K3_AVAILABLE:
    _logger.info("K3 adapter configured")
else:
    _logger.debug("K3 adapter not configured")
