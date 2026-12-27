"""SocratiCode integration for OKTIMAS.

SocratiCode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/giancarloerra/SocratiCode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOCRATICODE_URL',)
_SOCRATICODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOCRATICODE_ENDPOINT = _val
        break
_SOCRATICODE_AVAILABLE = bool(_SOCRATICODE_ENDPOINT)
_SOCRATICODE_IMPORT_ERROR = None if _SOCRATICODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SocratiCode adapter"
)


_logger = logging.getLogger("oktimas.socraticode")


def is_socraticode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOCRATICODE_AVAILABLE


def socraticode_memory_add(text: str, namespace: str = "socraticode") -> str:
    """Store a note in the OKTIMAS memory layer under the SocratiCode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def socraticode_memory_search(query: str, namespace: str = "socraticode", k: int = 3) -> list:
    """Search OKTIMAS memory for SocratiCode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def socraticode_get_info() -> dict:
    """Return SocratiCode integration info for discovery/registry."""
    return {
        "name": "SocratiCode",
        "repo": "https://github.com/giancarloerra/SocratiCode",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOCRATICODE_AVAILABLE,
        "load_error": _SOCRATICODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_socraticode_available",
            "socraticode_memory_add",
            "socraticode_memory_search",
        ],
    }


__all__ = [
    "is_socraticode_available",
    "socraticode_memory_add",
    "socraticode_memory_search",
    "socraticode_get_info",
]

if _SOCRATICODE_AVAILABLE:
    _logger.info("SocratiCode adapter configured")
else:
    _logger.debug("SocratiCode adapter not configured")
