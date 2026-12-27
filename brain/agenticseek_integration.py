"""AgenticSeek integration for OKTIMAS.

AgenticSeek (unverified) [297] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Fosowl/agenticSeek

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTICSEEK_URL',)
_AGENTICSEEK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTICSEEK_ENDPOINT = _val
        break
_AGENTICSEEK_AVAILABLE = bool(_AGENTICSEEK_ENDPOINT)
_AGENTICSEEK_IMPORT_ERROR = None if _AGENTICSEEK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AgenticSeek adapter"
)


_logger = logging.getLogger("oktimas.agenticseek")


def is_agenticseek_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTICSEEK_AVAILABLE


def agenticseek_memory_add(text: str, namespace: str = "agenticseek") -> str:
    """Store a note in the OKTIMAS memory layer under the AgenticSeek namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agenticseek_memory_search(query: str, namespace: str = "agenticseek", k: int = 3) -> list:
    """Search OKTIMAS memory for AgenticSeek notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agenticseek_get_info() -> dict:
    """Return AgenticSeek integration info for discovery/registry."""
    return {
        "name": "AgenticSeek",
        "repo": "https://github.com/Fosowl/agenticSeek",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTICSEEK_AVAILABLE,
        "load_error": _AGENTICSEEK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agenticseek_available",
            "agenticseek_memory_add",
            "agenticseek_memory_search",
        ],
    }


__all__ = [
    "is_agenticseek_available",
    "agenticseek_memory_add",
    "agenticseek_memory_search",
    "agenticseek_get_info",
]

if _AGENTICSEEK_AVAILABLE:
    _logger.info("AgenticSeek adapter configured")
else:
    _logger.debug("AgenticSeek adapter not configured")
