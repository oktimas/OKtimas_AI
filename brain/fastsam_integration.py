"""FastSAM integration for OKTIMAS.

FastSAM (unverified) [144] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CASIA-LMC-Lab/FastSAM

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FASTSAM_URL',)
_FASTSAM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FASTSAM_ENDPOINT = _val
        break
_FASTSAM_AVAILABLE = bool(_FASTSAM_ENDPOINT)
_FASTSAM_IMPORT_ERROR = None if _FASTSAM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FastSAM adapter"
)


_logger = logging.getLogger("oktimas.fastsam")


def is_fastsam_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FASTSAM_AVAILABLE


def fastsam_memory_add(text: str, namespace: str = "fastsam") -> str:
    """Store a note in the OKTIMAS memory layer under the FastSAM namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fastsam_memory_search(query: str, namespace: str = "fastsam", k: int = 3) -> list:
    """Search OKTIMAS memory for FastSAM notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fastsam_get_info() -> dict:
    """Return FastSAM integration info for discovery/registry."""
    return {
        "name": "FastSAM",
        "repo": "https://github.com/CASIA-LMC-Lab/FastSAM",
        "license": "unverified",
        "kind": "adapter",
        "available": _FASTSAM_AVAILABLE,
        "load_error": _FASTSAM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fastsam_available",
            "fastsam_memory_add",
            "fastsam_memory_search",
        ],
    }


__all__ = [
    "is_fastsam_available",
    "fastsam_memory_add",
    "fastsam_memory_search",
    "fastsam_get_info",
]

if _FASTSAM_AVAILABLE:
    _logger.info("FastSAM adapter configured")
else:
    _logger.debug("FastSAM adapter not configured")
