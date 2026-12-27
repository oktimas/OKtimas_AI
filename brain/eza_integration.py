"""eza integration for OKTIMAS.

eza (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eza-community/eza

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EZA_URL',)
_EZA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EZA_ENDPOINT = _val
        break
_EZA_AVAILABLE = bool(_EZA_ENDPOINT)
_EZA_IMPORT_ERROR = None if _EZA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the eza adapter"
)


_logger = logging.getLogger("oktimas.eza")


def is_eza_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EZA_AVAILABLE


def eza_memory_add(text: str, namespace: str = "eza") -> str:
    """Store a note in the OKTIMAS memory layer under the eza namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eza_memory_search(query: str, namespace: str = "eza", k: int = 3) -> list:
    """Search OKTIMAS memory for eza notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eza_get_info() -> dict:
    """Return eza integration info for discovery/registry."""
    return {
        "name": "eza",
        "repo": "https://github.com/eza-community/eza",
        "license": "unverified",
        "kind": "adapter",
        "available": _EZA_AVAILABLE,
        "load_error": _EZA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eza_available",
            "eza_memory_add",
            "eza_memory_search",
        ],
    }


__all__ = [
    "is_eza_available",
    "eza_memory_add",
    "eza_memory_search",
    "eza_get_info",
]

if _EZA_AVAILABLE:
    _logger.info("eza adapter configured")
else:
    _logger.debug("eza adapter not configured")
