"""Freeze-Omni integration for OKTIMAS.

Freeze-Omni (unverified) [205] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VITA-MLLM/Freeze-Omni

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEZE_OMNI_URL',)
_FREEZE_OMNI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEZE_OMNI_ENDPOINT = _val
        break
_FREEZE_OMNI_AVAILABLE = bool(_FREEZE_OMNI_ENDPOINT)
_FREEZE_OMNI_IMPORT_ERROR = None if _FREEZE_OMNI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Freeze-Omni adapter"
)


_logger = logging.getLogger("oktimas.freeze_omni")


def is_freeze_omni_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEZE_OMNI_AVAILABLE


def freeze_omni_memory_add(text: str, namespace: str = "freeze_omni") -> str:
    """Store a note in the OKTIMAS memory layer under the Freeze-Omni namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freeze_omni_memory_search(query: str, namespace: str = "freeze_omni", k: int = 3) -> list:
    """Search OKTIMAS memory for Freeze-Omni notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freeze_omni_get_info() -> dict:
    """Return Freeze-Omni integration info for discovery/registry."""
    return {
        "name": "Freeze-Omni",
        "repo": "https://github.com/VITA-MLLM/Freeze-Omni",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEZE_OMNI_AVAILABLE,
        "load_error": _FREEZE_OMNI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freeze_omni_available",
            "freeze_omni_memory_add",
            "freeze_omni_memory_search",
        ],
    }


__all__ = [
    "is_freeze_omni_available",
    "freeze_omni_memory_add",
    "freeze_omni_memory_search",
    "freeze_omni_get_info",
]

if _FREEZE_OMNI_AVAILABLE:
    _logger.info("Freeze-Omni adapter configured")
else:
    _logger.debug("Freeze-Omni adapter not configured")
