"""AionUi integration for OKTIMAS.

AionUi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iofficeai/aionui

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIONUI_URL',)
_AIONUI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIONUI_ENDPOINT = _val
        break
_AIONUI_AVAILABLE = bool(_AIONUI_ENDPOINT)
_AIONUI_IMPORT_ERROR = None if _AIONUI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AionUi adapter"
)


_logger = logging.getLogger("oktimas.aionui")


def is_aionui_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIONUI_AVAILABLE


def aionui_memory_add(text: str, namespace: str = "aionui") -> str:
    """Store a note in the OKTIMAS memory layer under the AionUi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aionui_memory_search(query: str, namespace: str = "aionui", k: int = 3) -> list:
    """Search OKTIMAS memory for AionUi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aionui_get_info() -> dict:
    """Return AionUi integration info for discovery/registry."""
    return {
        "name": "AionUi",
        "repo": "https://github.com/iofficeai/aionui",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIONUI_AVAILABLE,
        "load_error": _AIONUI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aionui_available",
            "aionui_memory_add",
            "aionui_memory_search",
        ],
    }


__all__ = [
    "is_aionui_available",
    "aionui_memory_add",
    "aionui_memory_search",
    "aionui_get_info",
]

if _AIONUI_AVAILABLE:
    _logger.info("AionUi adapter configured")
else:
    _logger.debug("AionUi adapter not configured")
