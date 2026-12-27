"""bit integration for OKTIMAS.

bit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/teambit/bit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIT_URL',)
_BIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIT_ENDPOINT = _val
        break
_BIT_AVAILABLE = bool(_BIT_ENDPOINT)
_BIT_IMPORT_ERROR = None if _BIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bit adapter"
)


_logger = logging.getLogger("oktimas.bit")


def is_bit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIT_AVAILABLE


def bit_memory_add(text: str, namespace: str = "bit") -> str:
    """Store a note in the OKTIMAS memory layer under the bit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bit_memory_search(query: str, namespace: str = "bit", k: int = 3) -> list:
    """Search OKTIMAS memory for bit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bit_get_info() -> dict:
    """Return bit integration info for discovery/registry."""
    return {
        "name": "bit",
        "repo": "https://github.com/teambit/bit",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIT_AVAILABLE,
        "load_error": _BIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bit_available",
            "bit_memory_add",
            "bit_memory_search",
        ],
    }


__all__ = [
    "is_bit_available",
    "bit_memory_add",
    "bit_memory_search",
    "bit_get_info",
]

if _BIT_AVAILABLE:
    _logger.info("bit adapter configured")
else:
    _logger.debug("bit adapter not configured")
