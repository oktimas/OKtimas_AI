"""excelize integration for OKTIMAS.

excelize (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qax-os/excelize

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXCELIZE_URL',)
_EXCELIZE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXCELIZE_ENDPOINT = _val
        break
_EXCELIZE_AVAILABLE = bool(_EXCELIZE_ENDPOINT)
_EXCELIZE_IMPORT_ERROR = None if _EXCELIZE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the excelize adapter"
)


_logger = logging.getLogger("oktimas.excelize")


def is_excelize_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXCELIZE_AVAILABLE


def excelize_memory_add(text: str, namespace: str = "excelize") -> str:
    """Store a note in the OKTIMAS memory layer under the excelize namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def excelize_memory_search(query: str, namespace: str = "excelize", k: int = 3) -> list:
    """Search OKTIMAS memory for excelize notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def excelize_get_info() -> dict:
    """Return excelize integration info for discovery/registry."""
    return {
        "name": "excelize",
        "repo": "https://github.com/qax-os/excelize",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXCELIZE_AVAILABLE,
        "load_error": _EXCELIZE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_excelize_available",
            "excelize_memory_add",
            "excelize_memory_search",
        ],
    }


__all__ = [
    "is_excelize_available",
    "excelize_memory_add",
    "excelize_memory_search",
    "excelize_get_info",
]

if _EXCELIZE_AVAILABLE:
    _logger.info("excelize adapter configured")
else:
    _logger.debug("excelize adapter not configured")
