"""SillyTavern integration for OKTIMAS.

SillyTavern (unverified) [319] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SillyTavern/SillyTavern

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SILLYTAVERN_URL',)
_SILLYTAVERN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SILLYTAVERN_ENDPOINT = _val
        break
_SILLYTAVERN_AVAILABLE = bool(_SILLYTAVERN_ENDPOINT)
_SILLYTAVERN_IMPORT_ERROR = None if _SILLYTAVERN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SillyTavern adapter"
)


_logger = logging.getLogger("oktimas.sillytavern")


def is_sillytavern_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SILLYTAVERN_AVAILABLE


def sillytavern_memory_add(text: str, namespace: str = "sillytavern") -> str:
    """Store a note in the OKTIMAS memory layer under the SillyTavern namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sillytavern_memory_search(query: str, namespace: str = "sillytavern", k: int = 3) -> list:
    """Search OKTIMAS memory for SillyTavern notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sillytavern_get_info() -> dict:
    """Return SillyTavern integration info for discovery/registry."""
    return {
        "name": "SillyTavern",
        "repo": "https://github.com/SillyTavern/SillyTavern",
        "license": "unverified",
        "kind": "adapter",
        "available": _SILLYTAVERN_AVAILABLE,
        "load_error": _SILLYTAVERN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sillytavern_available",
            "sillytavern_memory_add",
            "sillytavern_memory_search",
        ],
    }


__all__ = [
    "is_sillytavern_available",
    "sillytavern_memory_add",
    "sillytavern_memory_search",
    "sillytavern_get_info",
]

if _SILLYTAVERN_AVAILABLE:
    _logger.info("SillyTavern adapter configured")
else:
    _logger.debug("SillyTavern adapter not configured")
