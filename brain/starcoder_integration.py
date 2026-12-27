"""StarCoder integration for OKTIMAS.

StarCoder (unverified) [B196] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bigcode-project/starcoder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STARCODER_DIR',)
_STARCODER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STARCODER_ENDPOINT = _val
        break
_STARCODER_AVAILABLE = bool(_STARCODER_ENDPOINT)
_STARCODER_IMPORT_ERROR = None if _STARCODER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the StarCoder adapter"
)


_logger = logging.getLogger("oktimas.starcoder")


def is_starcoder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STARCODER_AVAILABLE


def starcoder_memory_add(text: str, namespace: str = "starcoder") -> str:
    """Store a note in the OKTIMAS memory layer under the StarCoder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def starcoder_memory_search(query: str, namespace: str = "starcoder", k: int = 3) -> list:
    """Search OKTIMAS memory for StarCoder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def starcoder_get_info() -> dict:
    """Return StarCoder integration info for discovery/registry."""
    return {
        "name": "StarCoder",
        "repo": "https://github.com/bigcode-project/starcoder",
        "license": "unverified",
        "kind": "adapter",
        "available": _STARCODER_AVAILABLE,
        "load_error": _STARCODER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_starcoder_available",
            "starcoder_memory_add",
            "starcoder_memory_search",
        ],
    }


__all__ = [
    "is_starcoder_available",
    "starcoder_memory_add",
    "starcoder_memory_search",
    "starcoder_get_info",
]

if _STARCODER_AVAILABLE:
    _logger.info("StarCoder adapter configured")
else:
    _logger.debug("StarCoder adapter not configured")
