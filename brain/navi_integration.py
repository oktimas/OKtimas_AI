"""navi integration for OKTIMAS.

navi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/denisidoro/navi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAVI_URL',)
_NAVI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAVI_ENDPOINT = _val
        break
_NAVI_AVAILABLE = bool(_NAVI_ENDPOINT)
_NAVI_IMPORT_ERROR = None if _NAVI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the navi adapter"
)


_logger = logging.getLogger("oktimas.navi")


def is_navi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAVI_AVAILABLE


def navi_memory_add(text: str, namespace: str = "navi") -> str:
    """Store a note in the OKTIMAS memory layer under the navi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def navi_memory_search(query: str, namespace: str = "navi", k: int = 3) -> list:
    """Search OKTIMAS memory for navi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def navi_get_info() -> dict:
    """Return navi integration info for discovery/registry."""
    return {
        "name": "navi",
        "repo": "https://github.com/denisidoro/navi",
        "license": "unverified",
        "kind": "adapter",
        "available": _NAVI_AVAILABLE,
        "load_error": _NAVI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_navi_available",
            "navi_memory_add",
            "navi_memory_search",
        ],
    }


__all__ = [
    "is_navi_available",
    "navi_memory_add",
    "navi_memory_search",
    "navi_get_info",
]

if _NAVI_AVAILABLE:
    _logger.info("navi adapter configured")
else:
    _logger.debug("navi adapter not configured")
