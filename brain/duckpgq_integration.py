"""DuckPGQ integration for OKTIMAS.

DuckPGQ (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cwida/duckpgq-extension

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DUCKPGQ_URL',)
_DUCKPGQ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DUCKPGQ_ENDPOINT = _val
        break
_DUCKPGQ_AVAILABLE = bool(_DUCKPGQ_ENDPOINT)
_DUCKPGQ_IMPORT_ERROR = None if _DUCKPGQ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DuckPGQ adapter"
)


_logger = logging.getLogger("oktimas.duckpgq")


def is_duckpgq_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DUCKPGQ_AVAILABLE


def duckpgq_memory_add(text: str, namespace: str = "duckpgq") -> str:
    """Store a note in the OKTIMAS memory layer under the DuckPGQ namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def duckpgq_memory_search(query: str, namespace: str = "duckpgq", k: int = 3) -> list:
    """Search OKTIMAS memory for DuckPGQ notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def duckpgq_get_info() -> dict:
    """Return DuckPGQ integration info for discovery/registry."""
    return {
        "name": "DuckPGQ",
        "repo": "https://github.com/cwida/duckpgq-extension",
        "license": "unverified",
        "kind": "adapter",
        "available": _DUCKPGQ_AVAILABLE,
        "load_error": _DUCKPGQ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_duckpgq_available",
            "duckpgq_memory_add",
            "duckpgq_memory_search",
        ],
    }


__all__ = [
    "is_duckpgq_available",
    "duckpgq_memory_add",
    "duckpgq_memory_search",
    "duckpgq_get_info",
]

if _DUCKPGQ_AVAILABLE:
    _logger.info("DuckPGQ adapter configured")
else:
    _logger.debug("DuckPGQ adapter not configured")
