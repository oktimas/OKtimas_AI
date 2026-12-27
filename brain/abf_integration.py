"""abf integration for OKTIMAS.

abf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alexclowe/abf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ABF_URL',)
_ABF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ABF_ENDPOINT = _val
        break
_ABF_AVAILABLE = bool(_ABF_ENDPOINT)
_ABF_IMPORT_ERROR = None if _ABF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the abf adapter"
)


_logger = logging.getLogger("oktimas.abf")


def is_abf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ABF_AVAILABLE


def abf_memory_add(text: str, namespace: str = "abf") -> str:
    """Store a note in the OKTIMAS memory layer under the abf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def abf_memory_search(query: str, namespace: str = "abf", k: int = 3) -> list:
    """Search OKTIMAS memory for abf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def abf_get_info() -> dict:
    """Return abf integration info for discovery/registry."""
    return {
        "name": "abf",
        "repo": "https://github.com/alexclowe/abf",
        "license": "unverified",
        "kind": "adapter",
        "available": _ABF_AVAILABLE,
        "load_error": _ABF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_abf_available",
            "abf_memory_add",
            "abf_memory_search",
        ],
    }


__all__ = [
    "is_abf_available",
    "abf_memory_add",
    "abf_memory_search",
    "abf_get_info",
]

if _ABF_AVAILABLE:
    _logger.info("abf adapter configured")
else:
    _logger.debug("abf adapter not configured")
