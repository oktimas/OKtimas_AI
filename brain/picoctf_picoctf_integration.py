"""picoCTF/picoCTF integration for OKTIMAS.

picoCTF/picoCTF (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/picoCTF/picoCTF

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PICOCTF_PICOCTF_URL',)
_PICOCTF_PICOCTF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PICOCTF_PICOCTF_ENDPOINT = _val
        break
_PICOCTF_PICOCTF_AVAILABLE = bool(_PICOCTF_PICOCTF_ENDPOINT)
_PICOCTF_PICOCTF_IMPORT_ERROR = None if _PICOCTF_PICOCTF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the picoCTF/picoCTF adapter"
)


_logger = logging.getLogger("oktimas.picoctf_picoctf")


def is_picoctf_picoctf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PICOCTF_PICOCTF_AVAILABLE


def picoctf_picoctf_memory_add(text: str, namespace: str = "picoctf_picoctf") -> str:
    """Store a note in the OKTIMAS memory layer under the picoCTF/picoCTF namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def picoctf_picoctf_memory_search(query: str, namespace: str = "picoctf_picoctf", k: int = 3) -> list:
    """Search OKTIMAS memory for picoCTF/picoCTF notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def picoctf_picoctf_get_info() -> dict:
    """Return picoCTF/picoCTF integration info for discovery/registry."""
    return {
        "name": "picoCTF/picoCTF",
        "repo": "https://github.com/picoCTF/picoCTF",
        "license": "unverified",
        "kind": "adapter",
        "available": _PICOCTF_PICOCTF_AVAILABLE,
        "load_error": _PICOCTF_PICOCTF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_picoctf_picoctf_available",
            "picoctf_picoctf_memory_add",
            "picoctf_picoctf_memory_search",
        ],
    }


__all__ = [
    "is_picoctf_picoctf_available",
    "picoctf_picoctf_memory_add",
    "picoctf_picoctf_memory_search",
    "picoctf_picoctf_get_info",
]

if _PICOCTF_PICOCTF_AVAILABLE:
    _logger.info("picoCTF/picoCTF adapter configured")
else:
    _logger.debug("picoCTF/picoCTF adapter not configured")
