"""masakhane-io/masakhane-mt integration for OKTIMAS.

masakhane-io/masakhane-mt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/masakhane-io/masakhane-mt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MASAKHANE_IO_MASAKHANE_MT_URL',)
_MASAKHANE_IO_MASAKHANE_MT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MASAKHANE_IO_MASAKHANE_MT_ENDPOINT = _val
        break
_MASAKHANE_IO_MASAKHANE_MT_AVAILABLE = bool(_MASAKHANE_IO_MASAKHANE_MT_ENDPOINT)
_MASAKHANE_IO_MASAKHANE_MT_IMPORT_ERROR = None if _MASAKHANE_IO_MASAKHANE_MT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the masakhane-io/masakhane-mt adapter"
)


_logger = logging.getLogger("oktimas.masakhane_io_masakhane_mt")


def is_masakhane_io_masakhane_mt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MASAKHANE_IO_MASAKHANE_MT_AVAILABLE


def masakhane_io_masakhane_mt_memory_add(text: str, namespace: str = "masakhane_io_masakhane_mt") -> str:
    """Store a note in the OKTIMAS memory layer under the masakhane-io/masakhane-mt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def masakhane_io_masakhane_mt_memory_search(query: str, namespace: str = "masakhane_io_masakhane_mt", k: int = 3) -> list:
    """Search OKTIMAS memory for masakhane-io/masakhane-mt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def masakhane_io_masakhane_mt_get_info() -> dict:
    """Return masakhane-io/masakhane-mt integration info for discovery/registry."""
    return {
        "name": "masakhane-io/masakhane-mt",
        "repo": "https://github.com/masakhane-io/masakhane-mt",
        "license": "unverified",
        "kind": "adapter",
        "available": _MASAKHANE_IO_MASAKHANE_MT_AVAILABLE,
        "load_error": _MASAKHANE_IO_MASAKHANE_MT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_masakhane_io_masakhane_mt_available",
            "masakhane_io_masakhane_mt_memory_add",
            "masakhane_io_masakhane_mt_memory_search",
        ],
    }


__all__ = [
    "is_masakhane_io_masakhane_mt_available",
    "masakhane_io_masakhane_mt_memory_add",
    "masakhane_io_masakhane_mt_memory_search",
    "masakhane_io_masakhane_mt_get_info",
]

if _MASAKHANE_IO_MASAKHANE_MT_AVAILABLE:
    _logger.info("masakhane-io/masakhane-mt adapter configured")
else:
    _logger.debug("masakhane-io/masakhane-mt adapter not configured")
