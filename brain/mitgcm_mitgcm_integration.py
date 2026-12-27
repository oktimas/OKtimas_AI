"""MITgcm/MITgcm integration for OKTIMAS.

MITgcm/MITgcm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MITgcm/MITgcm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MITGCM_MITGCM_URL',)
_MITGCM_MITGCM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MITGCM_MITGCM_ENDPOINT = _val
        break
_MITGCM_MITGCM_AVAILABLE = bool(_MITGCM_MITGCM_ENDPOINT)
_MITGCM_MITGCM_IMPORT_ERROR = None if _MITGCM_MITGCM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MITgcm/MITgcm adapter"
)


_logger = logging.getLogger("oktimas.mitgcm_mitgcm")


def is_mitgcm_mitgcm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MITGCM_MITGCM_AVAILABLE


def mitgcm_mitgcm_memory_add(text: str, namespace: str = "mitgcm_mitgcm") -> str:
    """Store a note in the OKTIMAS memory layer under the MITgcm/MITgcm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mitgcm_mitgcm_memory_search(query: str, namespace: str = "mitgcm_mitgcm", k: int = 3) -> list:
    """Search OKTIMAS memory for MITgcm/MITgcm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mitgcm_mitgcm_get_info() -> dict:
    """Return MITgcm/MITgcm integration info for discovery/registry."""
    return {
        "name": "MITgcm/MITgcm",
        "repo": "https://github.com/MITgcm/MITgcm",
        "license": "unverified",
        "kind": "adapter",
        "available": _MITGCM_MITGCM_AVAILABLE,
        "load_error": _MITGCM_MITGCM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mitgcm_mitgcm_available",
            "mitgcm_mitgcm_memory_add",
            "mitgcm_mitgcm_memory_search",
        ],
    }


__all__ = [
    "is_mitgcm_mitgcm_available",
    "mitgcm_mitgcm_memory_add",
    "mitgcm_mitgcm_memory_search",
    "mitgcm_mitgcm_get_info",
]

if _MITGCM_MITGCM_AVAILABLE:
    _logger.info("MITgcm/MITgcm adapter configured")
else:
    _logger.debug("MITgcm/MITgcm adapter not configured")
