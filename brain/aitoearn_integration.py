"""AiToEarn integration for OKTIMAS.

AiToEarn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yikart/aitoearn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AITOEARN_URL',)
_AITOEARN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AITOEARN_ENDPOINT = _val
        break
_AITOEARN_AVAILABLE = bool(_AITOEARN_ENDPOINT)
_AITOEARN_IMPORT_ERROR = None if _AITOEARN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AiToEarn adapter"
)


_logger = logging.getLogger("oktimas.aitoearn")


def is_aitoearn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AITOEARN_AVAILABLE


def aitoearn_memory_add(text: str, namespace: str = "aitoearn") -> str:
    """Store a note in the OKTIMAS memory layer under the AiToEarn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aitoearn_memory_search(query: str, namespace: str = "aitoearn", k: int = 3) -> list:
    """Search OKTIMAS memory for AiToEarn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aitoearn_get_info() -> dict:
    """Return AiToEarn integration info for discovery/registry."""
    return {
        "name": "AiToEarn",
        "repo": "https://github.com/yikart/aitoearn",
        "license": "unverified",
        "kind": "adapter",
        "available": _AITOEARN_AVAILABLE,
        "load_error": _AITOEARN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aitoearn_available",
            "aitoearn_memory_add",
            "aitoearn_memory_search",
        ],
    }


__all__ = [
    "is_aitoearn_available",
    "aitoearn_memory_add",
    "aitoearn_memory_search",
    "aitoearn_get_info",
]

if _AITOEARN_AVAILABLE:
    _logger.info("AiToEarn adapter configured")
else:
    _logger.debug("AiToEarn adapter not configured")
