"""RHVoice/RHVoice integration for OKTIMAS.

RHVoice/RHVoice (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/RHVoice/RHVoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RHVOICE_RHVOICE_URL',)
_RHVOICE_RHVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RHVOICE_RHVOICE_ENDPOINT = _val
        break
_RHVOICE_RHVOICE_AVAILABLE = bool(_RHVOICE_RHVOICE_ENDPOINT)
_RHVOICE_RHVOICE_IMPORT_ERROR = None if _RHVOICE_RHVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RHVoice/RHVoice adapter"
)


_logger = logging.getLogger("oktimas.rhvoice_rhvoice")


def is_rhvoice_rhvoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RHVOICE_RHVOICE_AVAILABLE


def rhvoice_rhvoice_memory_add(text: str, namespace: str = "rhvoice_rhvoice") -> str:
    """Store a note in the OKTIMAS memory layer under the RHVoice/RHVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rhvoice_rhvoice_memory_search(query: str, namespace: str = "rhvoice_rhvoice", k: int = 3) -> list:
    """Search OKTIMAS memory for RHVoice/RHVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rhvoice_rhvoice_get_info() -> dict:
    """Return RHVoice/RHVoice integration info for discovery/registry."""
    return {
        "name": "RHVoice/RHVoice",
        "repo": "https://github.com/RHVoice/RHVoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _RHVOICE_RHVOICE_AVAILABLE,
        "load_error": _RHVOICE_RHVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rhvoice_rhvoice_available",
            "rhvoice_rhvoice_memory_add",
            "rhvoice_rhvoice_memory_search",
        ],
    }


__all__ = [
    "is_rhvoice_rhvoice_available",
    "rhvoice_rhvoice_memory_add",
    "rhvoice_rhvoice_memory_search",
    "rhvoice_rhvoice_get_info",
]

if _RHVOICE_RHVOICE_AVAILABLE:
    _logger.info("RHVoice/RHVoice adapter configured")
else:
    _logger.debug("RHVoice/RHVoice adapter not configured")
