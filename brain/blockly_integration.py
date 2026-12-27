"""blockly integration for OKTIMAS.

blockly (unverified) [1411] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RaspberryPiFoundation/blockly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BLOCKLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BLOCKLY_ENDPOINT = _val
        break
_BLOCKLY_AVAILABLE = bool(_BLOCKLY_ENDPOINT)
_BLOCKLY_IMPORT_ERROR = None if _BLOCKLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the blockly adapter"
)


_logger = logging.getLogger("oktimas.blockly")


def is_blockly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BLOCKLY_AVAILABLE


def blockly_memory_add(text: str, namespace: str = "blockly") -> str:
    """Store a note in the OKTIMAS memory layer under the blockly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def blockly_memory_search(query: str, namespace: str = "blockly", k: int = 3) -> list:
    """Search OKTIMAS memory for blockly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def blockly_get_info() -> dict:
    """Return blockly integration info for discovery/registry."""
    return {
        "name": "blockly",
        "repo": "https://github.com/RaspberryPiFoundation/blockly",
        "license": "unverified",
        "kind": "adapter",
        "available": _BLOCKLY_AVAILABLE,
        "load_error": _BLOCKLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_blockly_available",
            "blockly_memory_add",
            "blockly_memory_search",
        ],
    }


__all__ = [
    "is_blockly_available",
    "blockly_memory_add",
    "blockly_memory_search",
    "blockly_get_info",
]

if _BLOCKLY_AVAILABLE:
    _logger.info("blockly adapter configured")
else:
    _logger.debug("blockly adapter not configured")
