"""greenbone/openvas-scanner integration for OKTIMAS.

greenbone/openvas-scanner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/greenbone/openvas-scanner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREENBONE_OPENVAS_SCANNER_URL',)
_GREENBONE_OPENVAS_SCANNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREENBONE_OPENVAS_SCANNER_ENDPOINT = _val
        break
_GREENBONE_OPENVAS_SCANNER_AVAILABLE = bool(_GREENBONE_OPENVAS_SCANNER_ENDPOINT)
_GREENBONE_OPENVAS_SCANNER_IMPORT_ERROR = None if _GREENBONE_OPENVAS_SCANNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the greenbone/openvas-scanner adapter"
)


_logger = logging.getLogger("oktimas.greenbone_openvas_scanner")


def is_greenbone_openvas_scanner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREENBONE_OPENVAS_SCANNER_AVAILABLE


def greenbone_openvas_scanner_memory_add(text: str, namespace: str = "greenbone_openvas_scanner") -> str:
    """Store a note in the OKTIMAS memory layer under the greenbone/openvas-scanner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def greenbone_openvas_scanner_memory_search(query: str, namespace: str = "greenbone_openvas_scanner", k: int = 3) -> list:
    """Search OKTIMAS memory for greenbone/openvas-scanner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def greenbone_openvas_scanner_get_info() -> dict:
    """Return greenbone/openvas-scanner integration info for discovery/registry."""
    return {
        "name": "greenbone/openvas-scanner",
        "repo": "https://github.com/greenbone/openvas-scanner",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREENBONE_OPENVAS_SCANNER_AVAILABLE,
        "load_error": _GREENBONE_OPENVAS_SCANNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_greenbone_openvas_scanner_available",
            "greenbone_openvas_scanner_memory_add",
            "greenbone_openvas_scanner_memory_search",
        ],
    }


__all__ = [
    "is_greenbone_openvas_scanner_available",
    "greenbone_openvas_scanner_memory_add",
    "greenbone_openvas_scanner_memory_search",
    "greenbone_openvas_scanner_get_info",
]

if _GREENBONE_OPENVAS_SCANNER_AVAILABLE:
    _logger.info("greenbone/openvas-scanner adapter configured")
else:
    _logger.debug("greenbone/openvas-scanner adapter not configured")
