"""Nostr NIPs integration for OKTIMAS.

Nostr NIPs (unverified) [250] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nostr-protocol/nips

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOSTR_NIPS_URL',)
_NOSTR_NIPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOSTR_NIPS_ENDPOINT = _val
        break
_NOSTR_NIPS_AVAILABLE = bool(_NOSTR_NIPS_ENDPOINT)
_NOSTR_NIPS_IMPORT_ERROR = None if _NOSTR_NIPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Nostr NIPs adapter"
)


_logger = logging.getLogger("oktimas.nostr_nips")


def is_nostr_nips_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOSTR_NIPS_AVAILABLE


def nostr_nips_memory_add(text: str, namespace: str = "nostr_nips") -> str:
    """Store a note in the OKTIMAS memory layer under the Nostr NIPs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nostr_nips_memory_search(query: str, namespace: str = "nostr_nips", k: int = 3) -> list:
    """Search OKTIMAS memory for Nostr NIPs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nostr_nips_get_info() -> dict:
    """Return Nostr NIPs integration info for discovery/registry."""
    return {
        "name": "Nostr NIPs",
        "repo": "https://github.com/nostr-protocol/nips",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOSTR_NIPS_AVAILABLE,
        "load_error": _NOSTR_NIPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nostr_nips_available",
            "nostr_nips_memory_add",
            "nostr_nips_memory_search",
        ],
    }


__all__ = [
    "is_nostr_nips_available",
    "nostr_nips_memory_add",
    "nostr_nips_memory_search",
    "nostr_nips_get_info",
]

if _NOSTR_NIPS_AVAILABLE:
    _logger.info("Nostr NIPs adapter configured")
else:
    _logger.debug("Nostr NIPs adapter not configured")
