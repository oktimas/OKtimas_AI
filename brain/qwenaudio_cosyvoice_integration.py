"""CosyVoice integration for OKTIMAS.

CosyVoice (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qwenaudio/cosyvoice

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QWENAUDIO_COSYVOICE_URL',)
_QWENAUDIO_COSYVOICE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QWENAUDIO_COSYVOICE_ENDPOINT = _val
        break
_QWENAUDIO_COSYVOICE_AVAILABLE = bool(_QWENAUDIO_COSYVOICE_ENDPOINT)
_QWENAUDIO_COSYVOICE_IMPORT_ERROR = None if _QWENAUDIO_COSYVOICE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CosyVoice adapter"
)


_logger = logging.getLogger("oktimas.qwenaudio_cosyvoice")


def is_qwenaudio_cosyvoice_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QWENAUDIO_COSYVOICE_AVAILABLE


def qwenaudio_cosyvoice_memory_add(text: str, namespace: str = "qwenaudio_cosyvoice") -> str:
    """Store a note in the OKTIMAS memory layer under the CosyVoice namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qwenaudio_cosyvoice_memory_search(query: str, namespace: str = "qwenaudio_cosyvoice", k: int = 3) -> list:
    """Search OKTIMAS memory for CosyVoice notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qwenaudio_cosyvoice_get_info() -> dict:
    """Return CosyVoice integration info for discovery/registry."""
    return {
        "name": "CosyVoice",
        "repo": "https://github.com/qwenaudio/cosyvoice",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _QWENAUDIO_COSYVOICE_AVAILABLE,
        "load_error": _QWENAUDIO_COSYVOICE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qwenaudio_cosyvoice_available",
            "qwenaudio_cosyvoice_memory_add",
            "qwenaudio_cosyvoice_memory_search",
        ],
    }


__all__ = [
    "is_qwenaudio_cosyvoice_available",
    "qwenaudio_cosyvoice_memory_add",
    "qwenaudio_cosyvoice_memory_search",
    "qwenaudio_cosyvoice_get_info",
]

if _QWENAUDIO_COSYVOICE_AVAILABLE:
    _logger.info("CosyVoice adapter configured")
else:
    _logger.debug("CosyVoice adapter not configured")
