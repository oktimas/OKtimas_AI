"""SigNoz integration for OKTIMAS.

SigNoz (unverified) [402] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SigNoz/signoz

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SIGNOZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIGNOZ_ENDPOINT = _val
        break
_SIGNOZ_AVAILABLE = bool(_SIGNOZ_ENDPOINT)
_SIGNOZ_IMPORT_ERROR = None if _SIGNOZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SigNoz adapter"
)


_logger = logging.getLogger("oktimas.signoz")


def is_signoz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIGNOZ_AVAILABLE


def signoz_memory_add(text: str, namespace: str = "signoz") -> str:
    """Store a note in the OKTIMAS memory layer under the SigNoz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def signoz_memory_search(query: str, namespace: str = "signoz", k: int = 3) -> list:
    """Search OKTIMAS memory for SigNoz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def signoz_get_info() -> dict:
    """Return SigNoz integration info for discovery/registry."""
    return {
        "name": "SigNoz",
        "repo": "https://github.com/SigNoz/signoz",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIGNOZ_AVAILABLE,
        "load_error": _SIGNOZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_signoz_available",
            "signoz_memory_add",
            "signoz_memory_search",
        ],
    }


__all__ = [
    "is_signoz_available",
    "signoz_memory_add",
    "signoz_memory_search",
    "signoz_get_info",
]

if _SIGNOZ_AVAILABLE:
    _logger.info("SigNoz adapter configured")
else:
    _logger.debug("SigNoz adapter not configured")
