"""NCCL integration for OKTIMAS.

NCCL (unverified) [356] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA/nccl

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NCCL_URL',)
_NCCL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NCCL_ENDPOINT = _val
        break
_NCCL_AVAILABLE = bool(_NCCL_ENDPOINT)
_NCCL_IMPORT_ERROR = None if _NCCL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NCCL adapter"
)


_logger = logging.getLogger("oktimas.nccl")


def is_nccl_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NCCL_AVAILABLE


def nccl_memory_add(text: str, namespace: str = "nccl") -> str:
    """Store a note in the OKTIMAS memory layer under the NCCL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nccl_memory_search(query: str, namespace: str = "nccl", k: int = 3) -> list:
    """Search OKTIMAS memory for NCCL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nccl_get_info() -> dict:
    """Return NCCL integration info for discovery/registry."""
    return {
        "name": "NCCL",
        "repo": "https://github.com/NVIDIA/nccl",
        "license": "unverified",
        "kind": "adapter",
        "available": _NCCL_AVAILABLE,
        "load_error": _NCCL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nccl_available",
            "nccl_memory_add",
            "nccl_memory_search",
        ],
    }


__all__ = [
    "is_nccl_available",
    "nccl_memory_add",
    "nccl_memory_search",
    "nccl_get_info",
]

if _NCCL_AVAILABLE:
    _logger.info("NCCL adapter configured")
else:
    _logger.debug("NCCL adapter not configured")
