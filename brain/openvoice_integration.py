"""OpenVoice integration for OKTIMAS.

OpenVoice (unverified) [723] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/myshell-ai/OpenVoice

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVOICE_ENDPOINT = _val
        break
_OPENVOICE_AVAILABLE = bool(_OPENVOICE_ENDPOINT)
_OPENVOICE_IMPORT_ERROR = None if _OPENVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenVoice adapter"
)


_logger = logging.getLogger("oktimas.openvoice")


def is_openvoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVOICE_AVAILABLE


def openvoice_memory_add(text: str, namespace: str = "openvoice") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvoice_memory_search(query: str, namespace: str = "openvoice", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvoice_get_info() -> dict:
    """Return OpenVoice integration info for discovery/registry."""
    return {
        "name": "OpenVoice",
        "repo": "https://github.com/myshell-ai/OpenVoice",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVOICE_AVAILABLE,
        "load_error": _OPENVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvoice_available",
            "openvoice_memory_add",
            "openvoice_memory_search",
        ],
    }


__all__ = [
    "is_openvoice_available",
    "openvoice_memory_add",
    "openvoice_memory_search",
    "openvoice_get_info",
]

if _OPENVOICE_AVAILABLE:
    _logger.info("OpenVoice adapter configured")
else:
    _logger.debug("OpenVoice adapter not configured")
