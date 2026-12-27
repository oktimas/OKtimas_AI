"""chrys87/fenrir integration for OKTIMAS.

chrys87/fenrir (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/chrys87/fenrir

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHRYS87_FENRIR_URL',)
_CHRYS87_FENRIR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHRYS87_FENRIR_ENDPOINT = _val
        break
_CHRYS87_FENRIR_AVAILABLE = bool(_CHRYS87_FENRIR_ENDPOINT)
_CHRYS87_FENRIR_IMPORT_ERROR = None if _CHRYS87_FENRIR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the chrys87/fenrir adapter"
)


_logger = logging.getLogger("oktimas.chrys87_fenrir")


def is_chrys87_fenrir_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHRYS87_FENRIR_AVAILABLE


def chrys87_fenrir_memory_add(text: str, namespace: str = "chrys87_fenrir") -> str:
    """Store a note in the OKTIMAS memory layer under the chrys87/fenrir namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chrys87_fenrir_memory_search(query: str, namespace: str = "chrys87_fenrir", k: int = 3) -> list:
    """Search OKTIMAS memory for chrys87/fenrir notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chrys87_fenrir_get_info() -> dict:
    """Return chrys87/fenrir integration info for discovery/registry."""
    return {
        "name": "chrys87/fenrir",
        "repo": "https://github.com/chrys87/fenrir",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHRYS87_FENRIR_AVAILABLE,
        "load_error": _CHRYS87_FENRIR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chrys87_fenrir_available",
            "chrys87_fenrir_memory_add",
            "chrys87_fenrir_memory_search",
        ],
    }


__all__ = [
    "is_chrys87_fenrir_available",
    "chrys87_fenrir_memory_add",
    "chrys87_fenrir_memory_search",
    "chrys87_fenrir_get_info",
]

if _CHRYS87_FENRIR_AVAILABLE:
    _logger.info("chrys87/fenrir adapter configured")
else:
    _logger.debug("chrys87/fenrir adapter not configured")
