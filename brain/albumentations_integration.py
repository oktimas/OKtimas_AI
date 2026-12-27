"""Albumentations integration for OKTIMAS.

Albumentations (unverified) [161] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/albumentations-team/albumentations

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALBUMENTATIONS_URL',)
_ALBUMENTATIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALBUMENTATIONS_ENDPOINT = _val
        break
_ALBUMENTATIONS_AVAILABLE = bool(_ALBUMENTATIONS_ENDPOINT)
_ALBUMENTATIONS_IMPORT_ERROR = None if _ALBUMENTATIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Albumentations adapter"
)


_logger = logging.getLogger("oktimas.albumentations")


def is_albumentations_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALBUMENTATIONS_AVAILABLE


def albumentations_memory_add(text: str, namespace: str = "albumentations") -> str:
    """Store a note in the OKTIMAS memory layer under the Albumentations namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def albumentations_memory_search(query: str, namespace: str = "albumentations", k: int = 3) -> list:
    """Search OKTIMAS memory for Albumentations notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def albumentations_get_info() -> dict:
    """Return Albumentations integration info for discovery/registry."""
    return {
        "name": "Albumentations",
        "repo": "https://github.com/albumentations-team/albumentations",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALBUMENTATIONS_AVAILABLE,
        "load_error": _ALBUMENTATIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_albumentations_available",
            "albumentations_memory_add",
            "albumentations_memory_search",
        ],
    }


__all__ = [
    "is_albumentations_available",
    "albumentations_memory_add",
    "albumentations_memory_search",
    "albumentations_get_info",
]

if _ALBUMENTATIONS_AVAILABLE:
    _logger.info("Albumentations adapter configured")
else:
    _logger.debug("Albumentations adapter not configured")
