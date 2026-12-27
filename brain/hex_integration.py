"""hex integration for OKTIMAS.

hex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anomalyco/hex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HEX_URL',)
_HEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HEX_ENDPOINT = _val
        break
_HEX_AVAILABLE = bool(_HEX_ENDPOINT)
_HEX_IMPORT_ERROR = None if _HEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hex adapter"
)


_logger = logging.getLogger("oktimas.hex")


def is_hex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HEX_AVAILABLE


def hex_memory_add(text: str, namespace: str = "hex") -> str:
    """Store a note in the OKTIMAS memory layer under the hex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hex_memory_search(query: str, namespace: str = "hex", k: int = 3) -> list:
    """Search OKTIMAS memory for hex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hex_get_info() -> dict:
    """Return hex integration info for discovery/registry."""
    return {
        "name": "hex",
        "repo": "https://github.com/anomalyco/hex",
        "license": "unverified",
        "kind": "adapter",
        "available": _HEX_AVAILABLE,
        "load_error": _HEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hex_available",
            "hex_memory_add",
            "hex_memory_search",
        ],
    }


__all__ = [
    "is_hex_available",
    "hex_memory_add",
    "hex_memory_search",
    "hex_get_info",
]

if _HEX_AVAILABLE:
    _logger.info("hex adapter configured")
else:
    _logger.debug("hex adapter not configured")
