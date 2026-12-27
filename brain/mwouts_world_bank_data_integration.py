"""mwouts/world_bank_data integration for OKTIMAS.

mwouts/world_bank_data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mwouts/world_bank_data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MWOUTS_WORLD_BANK_DATA_URL',)
_MWOUTS_WORLD_BANK_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MWOUTS_WORLD_BANK_DATA_ENDPOINT = _val
        break
_MWOUTS_WORLD_BANK_DATA_AVAILABLE = bool(_MWOUTS_WORLD_BANK_DATA_ENDPOINT)
_MWOUTS_WORLD_BANK_DATA_IMPORT_ERROR = None if _MWOUTS_WORLD_BANK_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mwouts/world_bank_data adapter"
)


_logger = logging.getLogger("oktimas.mwouts_world_bank_data")


def is_mwouts_world_bank_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MWOUTS_WORLD_BANK_DATA_AVAILABLE


def mwouts_world_bank_data_memory_add(text: str, namespace: str = "mwouts_world_bank_data") -> str:
    """Store a note in the OKTIMAS memory layer under the mwouts/world_bank_data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mwouts_world_bank_data_memory_search(query: str, namespace: str = "mwouts_world_bank_data", k: int = 3) -> list:
    """Search OKTIMAS memory for mwouts/world_bank_data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mwouts_world_bank_data_get_info() -> dict:
    """Return mwouts/world_bank_data integration info for discovery/registry."""
    return {
        "name": "mwouts/world_bank_data",
        "repo": "https://github.com/mwouts/world_bank_data",
        "license": "unverified",
        "kind": "adapter",
        "available": _MWOUTS_WORLD_BANK_DATA_AVAILABLE,
        "load_error": _MWOUTS_WORLD_BANK_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mwouts_world_bank_data_available",
            "mwouts_world_bank_data_memory_add",
            "mwouts_world_bank_data_memory_search",
        ],
    }


__all__ = [
    "is_mwouts_world_bank_data_available",
    "mwouts_world_bank_data_memory_add",
    "mwouts_world_bank_data_memory_search",
    "mwouts_world_bank_data_get_info",
]

if _MWOUTS_WORLD_BANK_DATA_AVAILABLE:
    _logger.info("mwouts/world_bank_data adapter configured")
else:
    _logger.debug("mwouts/world_bank_data adapter not configured")
