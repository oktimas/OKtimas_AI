"""amitmerchant1990/pomolectron integration for OKTIMAS.

amitmerchant1990/pomolectron (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amitmerchant1990/pomolectron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMITMERCHANT1990_POMOLECTRON_URL',)
_AMITMERCHANT1990_POMOLECTRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMITMERCHANT1990_POMOLECTRON_ENDPOINT = _val
        break
_AMITMERCHANT1990_POMOLECTRON_AVAILABLE = bool(_AMITMERCHANT1990_POMOLECTRON_ENDPOINT)
_AMITMERCHANT1990_POMOLECTRON_IMPORT_ERROR = None if _AMITMERCHANT1990_POMOLECTRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the amitmerchant1990/pomolectron adapter"
)


_logger = logging.getLogger("oktimas.amitmerchant1990_pomolectron")


def is_amitmerchant1990_pomolectron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMITMERCHANT1990_POMOLECTRON_AVAILABLE


def amitmerchant1990_pomolectron_memory_add(text: str, namespace: str = "amitmerchant1990_pomolectron") -> str:
    """Store a note in the OKTIMAS memory layer under the amitmerchant1990/pomolectron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amitmerchant1990_pomolectron_memory_search(query: str, namespace: str = "amitmerchant1990_pomolectron", k: int = 3) -> list:
    """Search OKTIMAS memory for amitmerchant1990/pomolectron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amitmerchant1990_pomolectron_get_info() -> dict:
    """Return amitmerchant1990/pomolectron integration info for discovery/registry."""
    return {
        "name": "amitmerchant1990/pomolectron",
        "repo": "https://github.com/amitmerchant1990/pomolectron",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMITMERCHANT1990_POMOLECTRON_AVAILABLE,
        "load_error": _AMITMERCHANT1990_POMOLECTRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amitmerchant1990_pomolectron_available",
            "amitmerchant1990_pomolectron_memory_add",
            "amitmerchant1990_pomolectron_memory_search",
        ],
    }


__all__ = [
    "is_amitmerchant1990_pomolectron_available",
    "amitmerchant1990_pomolectron_memory_add",
    "amitmerchant1990_pomolectron_memory_search",
    "amitmerchant1990_pomolectron_get_info",
]

if _AMITMERCHANT1990_POMOLECTRON_AVAILABLE:
    _logger.info("amitmerchant1990/pomolectron adapter configured")
else:
    _logger.debug("amitmerchant1990/pomolectron adapter not configured")
