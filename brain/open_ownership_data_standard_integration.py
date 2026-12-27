"""Open Ownership Data Standard integration for OKTIMAS.

Open Ownership Data Standard (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openownership/data-standard

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_OWNERSHIP_DATA_STANDARD_URL',)
_OPEN_OWNERSHIP_DATA_STANDARD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_OWNERSHIP_DATA_STANDARD_ENDPOINT = _val
        break
_OPEN_OWNERSHIP_DATA_STANDARD_AVAILABLE = bool(_OPEN_OWNERSHIP_DATA_STANDARD_ENDPOINT)
_OPEN_OWNERSHIP_DATA_STANDARD_IMPORT_ERROR = None if _OPEN_OWNERSHIP_DATA_STANDARD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Ownership Data Standard adapter"
)


_logger = logging.getLogger("oktimas.open_ownership_data_standard")


def is_open_ownership_data_standard_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_OWNERSHIP_DATA_STANDARD_AVAILABLE


def open_ownership_data_standard_memory_add(text: str, namespace: str = "open_ownership_data_standard") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Ownership Data Standard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_ownership_data_standard_memory_search(query: str, namespace: str = "open_ownership_data_standard", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Ownership Data Standard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_ownership_data_standard_get_info() -> dict:
    """Return Open Ownership Data Standard integration info for discovery/registry."""
    return {
        "name": "Open Ownership Data Standard",
        "repo": "https://github.com/openownership/data-standard",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_OWNERSHIP_DATA_STANDARD_AVAILABLE,
        "load_error": _OPEN_OWNERSHIP_DATA_STANDARD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_ownership_data_standard_available",
            "open_ownership_data_standard_memory_add",
            "open_ownership_data_standard_memory_search",
        ],
    }


__all__ = [
    "is_open_ownership_data_standard_available",
    "open_ownership_data_standard_memory_add",
    "open_ownership_data_standard_memory_search",
    "open_ownership_data_standard_get_info",
]

if _OPEN_OWNERSHIP_DATA_STANDARD_AVAILABLE:
    _logger.info("Open Ownership Data Standard adapter configured")
else:
    _logger.debug("Open Ownership Data Standard adapter not configured")
