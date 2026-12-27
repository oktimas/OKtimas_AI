"""AutoCodeRover integration for OKTIMAS.

AutoCodeRover (unverified) [469] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AutoCodeRover/AutoCodeRover

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AUTOCODEROVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOCODEROVER_ENDPOINT = _val
        break
_AUTOCODEROVER_AVAILABLE = bool(_AUTOCODEROVER_ENDPOINT)
_AUTOCODEROVER_IMPORT_ERROR = None if _AUTOCODEROVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoCodeRover adapter"
)


_logger = logging.getLogger("oktimas.autocoderover")


def is_autocoderover_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOCODEROVER_AVAILABLE


def autocoderover_memory_add(text: str, namespace: str = "autocoderover") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoCodeRover namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autocoderover_memory_search(query: str, namespace: str = "autocoderover", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoCodeRover notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autocoderover_get_info() -> dict:
    """Return AutoCodeRover integration info for discovery/registry."""
    return {
        "name": "AutoCodeRover",
        "repo": "https://github.com/AutoCodeRover/AutoCodeRover",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOCODEROVER_AVAILABLE,
        "load_error": _AUTOCODEROVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autocoderover_available",
            "autocoderover_memory_add",
            "autocoderover_memory_search",
        ],
    }


__all__ = [
    "is_autocoderover_available",
    "autocoderover_memory_add",
    "autocoderover_memory_search",
    "autocoderover_get_info",
]

if _AUTOCODEROVER_AVAILABLE:
    _logger.info("AutoCodeRover adapter configured")
else:
    _logger.debug("AutoCodeRover adapter not configured")
