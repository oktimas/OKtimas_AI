"""hledger integration for OKTIMAS.

hledger (unverified) [576] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hledgerorg/hledger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_HLEDGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HLEDGER_ENDPOINT = _val
        break
_HLEDGER_AVAILABLE = bool(_HLEDGER_ENDPOINT)
_HLEDGER_IMPORT_ERROR = None if _HLEDGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hledger adapter"
)


_logger = logging.getLogger("oktimas.hledger")


def is_hledger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HLEDGER_AVAILABLE


def hledger_memory_add(text: str, namespace: str = "hledger") -> str:
    """Store a note in the OKTIMAS memory layer under the hledger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hledger_memory_search(query: str, namespace: str = "hledger", k: int = 3) -> list:
    """Search OKTIMAS memory for hledger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hledger_get_info() -> dict:
    """Return hledger integration info for discovery/registry."""
    return {
        "name": "hledger",
        "repo": "https://github.com/hledgerorg/hledger",
        "license": "unverified",
        "kind": "adapter",
        "available": _HLEDGER_AVAILABLE,
        "load_error": _HLEDGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hledger_available",
            "hledger_memory_add",
            "hledger_memory_search",
        ],
    }


__all__ = [
    "is_hledger_available",
    "hledger_memory_add",
    "hledger_memory_search",
    "hledger_get_info",
]

if _HLEDGER_AVAILABLE:
    _logger.info("hledger adapter configured")
else:
    _logger.debug("hledger adapter not configured")
