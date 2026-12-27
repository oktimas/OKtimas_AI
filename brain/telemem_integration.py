"""TeleMem integration for OKTIMAS.

TeleMem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TeleAI-UAGI/telemem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TELEMEM_URL',)
_TELEMEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TELEMEM_ENDPOINT = _val
        break
_TELEMEM_AVAILABLE = bool(_TELEMEM_ENDPOINT)
_TELEMEM_IMPORT_ERROR = None if _TELEMEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TeleMem adapter"
)


_logger = logging.getLogger("oktimas.telemem")


def is_telemem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TELEMEM_AVAILABLE


def telemem_memory_add(text: str, namespace: str = "telemem") -> str:
    """Store a note in the OKTIMAS memory layer under the TeleMem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def telemem_memory_search(query: str, namespace: str = "telemem", k: int = 3) -> list:
    """Search OKTIMAS memory for TeleMem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def telemem_get_info() -> dict:
    """Return TeleMem integration info for discovery/registry."""
    return {
        "name": "TeleMem",
        "repo": "https://github.com/TeleAI-UAGI/telemem",
        "license": "unverified",
        "kind": "adapter",
        "available": _TELEMEM_AVAILABLE,
        "load_error": _TELEMEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_telemem_available",
            "telemem_memory_add",
            "telemem_memory_search",
        ],
    }


__all__ = [
    "is_telemem_available",
    "telemem_memory_add",
    "telemem_memory_search",
    "telemem_get_info",
]

if _TELEMEM_AVAILABLE:
    _logger.info("TeleMem adapter configured")
else:
    _logger.debug("TeleMem adapter not configured")
