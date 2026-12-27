"""LND integration for OKTIMAS.

LND (unverified) [628] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lightningnetwork/lnd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LND_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LND_ENDPOINT = _val
        break
_LND_AVAILABLE = bool(_LND_ENDPOINT)
_LND_IMPORT_ERROR = None if _LND_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LND adapter"
)


_logger = logging.getLogger("oktimas.lnd")


def is_lnd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LND_AVAILABLE


def lnd_memory_add(text: str, namespace: str = "lnd") -> str:
    """Store a note in the OKTIMAS memory layer under the LND namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lnd_memory_search(query: str, namespace: str = "lnd", k: int = 3) -> list:
    """Search OKTIMAS memory for LND notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lnd_get_info() -> dict:
    """Return LND integration info for discovery/registry."""
    return {
        "name": "LND",
        "repo": "https://github.com/lightningnetwork/lnd",
        "license": "unverified",
        "kind": "adapter",
        "available": _LND_AVAILABLE,
        "load_error": _LND_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lnd_available",
            "lnd_memory_add",
            "lnd_memory_search",
        ],
    }


__all__ = [
    "is_lnd_available",
    "lnd_memory_add",
    "lnd_memory_search",
    "lnd_get_info",
]

if _LND_AVAILABLE:
    _logger.info("LND adapter configured")
else:
    _logger.debug("LND adapter not configured")
