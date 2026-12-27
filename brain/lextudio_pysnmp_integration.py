"""lextudio/pysnmp integration for OKTIMAS.

lextudio/pysnmp (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lextudio/pysnmp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEXTUDIO_PYSNMP_URL',)
_LEXTUDIO_PYSNMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEXTUDIO_PYSNMP_ENDPOINT = _val
        break
_LEXTUDIO_PYSNMP_AVAILABLE = bool(_LEXTUDIO_PYSNMP_ENDPOINT)
_LEXTUDIO_PYSNMP_IMPORT_ERROR = None if _LEXTUDIO_PYSNMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the lextudio/pysnmp adapter"
)


_logger = logging.getLogger("oktimas.lextudio_pysnmp")


def is_lextudio_pysnmp_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEXTUDIO_PYSNMP_AVAILABLE


def lextudio_pysnmp_memory_add(text: str, namespace: str = "lextudio_pysnmp") -> str:
    """Store a note in the OKTIMAS memory layer under the lextudio/pysnmp namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lextudio_pysnmp_memory_search(query: str, namespace: str = "lextudio_pysnmp", k: int = 3) -> list:
    """Search OKTIMAS memory for lextudio/pysnmp notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lextudio_pysnmp_get_info() -> dict:
    """Return lextudio/pysnmp integration info for discovery/registry."""
    return {
        "name": "lextudio/pysnmp",
        "repo": "https://github.com/lextudio/pysnmp",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEXTUDIO_PYSNMP_AVAILABLE,
        "load_error": _LEXTUDIO_PYSNMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lextudio_pysnmp_available",
            "lextudio_pysnmp_memory_add",
            "lextudio_pysnmp_memory_search",
        ],
    }


__all__ = [
    "is_lextudio_pysnmp_available",
    "lextudio_pysnmp_memory_add",
    "lextudio_pysnmp_memory_search",
    "lextudio_pysnmp_get_info",
]

if _LEXTUDIO_PYSNMP_AVAILABLE:
    _logger.info("lextudio/pysnmp adapter configured")
else:
    _logger.debug("lextudio/pysnmp adapter not configured")
