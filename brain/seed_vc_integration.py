"""Seed-VC integration for OKTIMAS.

Seed-VC (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/plachtaa/seed-vc

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEED_VC_URL',)
_SEED_VC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEED_VC_ENDPOINT = _val
        break
_SEED_VC_AVAILABLE = bool(_SEED_VC_ENDPOINT)
_SEED_VC_IMPORT_ERROR = None if _SEED_VC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Seed-VC adapter"
)


_logger = logging.getLogger("oktimas.seed_vc")


def is_seed_vc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEED_VC_AVAILABLE


def seed_vc_memory_add(text: str, namespace: str = "seed_vc") -> str:
    """Store a note in the OKTIMAS memory layer under the Seed-VC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seed_vc_memory_search(query: str, namespace: str = "seed_vc", k: int = 3) -> list:
    """Search OKTIMAS memory for Seed-VC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seed_vc_get_info() -> dict:
    """Return Seed-VC integration info for discovery/registry."""
    return {
        "name": "Seed-VC",
        "repo": "https://github.com/plachtaa/seed-vc",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEED_VC_AVAILABLE,
        "load_error": _SEED_VC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seed_vc_available",
            "seed_vc_memory_add",
            "seed_vc_memory_search",
        ],
    }


__all__ = [
    "is_seed_vc_available",
    "seed_vc_memory_add",
    "seed_vc_memory_search",
    "seed_vc_get_info",
]

if _SEED_VC_AVAILABLE:
    _logger.info("Seed-VC adapter configured")
else:
    _logger.debug("Seed-VC adapter not configured")
