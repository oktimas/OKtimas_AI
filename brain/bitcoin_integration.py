"""Bitcoin Core integration for OKTIMAS.

Bitcoin Core (unverified) [613] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bitcoin/bitcoin

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BITCOIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BITCOIN_ENDPOINT = _val
        break
_BITCOIN_AVAILABLE = bool(_BITCOIN_ENDPOINT)
_BITCOIN_IMPORT_ERROR = None if _BITCOIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bitcoin Core adapter"
)


_logger = logging.getLogger("oktimas.bitcoin")


def is_bitcoin_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BITCOIN_AVAILABLE


def bitcoin_memory_add(text: str, namespace: str = "bitcoin") -> str:
    """Store a note in the OKTIMAS memory layer under the Bitcoin Core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bitcoin_memory_search(query: str, namespace: str = "bitcoin", k: int = 3) -> list:
    """Search OKTIMAS memory for Bitcoin Core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bitcoin_get_info() -> dict:
    """Return Bitcoin Core integration info for discovery/registry."""
    return {
        "name": "Bitcoin Core",
        "repo": "https://github.com/bitcoin/bitcoin",
        "license": "unverified",
        "kind": "adapter",
        "available": _BITCOIN_AVAILABLE,
        "load_error": _BITCOIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bitcoin_available",
            "bitcoin_memory_add",
            "bitcoin_memory_search",
        ],
    }


__all__ = [
    "is_bitcoin_available",
    "bitcoin_memory_add",
    "bitcoin_memory_search",
    "bitcoin_get_info",
]

if _BITCOIN_AVAILABLE:
    _logger.info("Bitcoin Core adapter configured")
else:
    _logger.debug("Bitcoin Core adapter not configured")
