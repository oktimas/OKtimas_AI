"""mchehab/zbar integration for OKTIMAS.

mchehab/zbar (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mchehab/zbar

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MCHEHAB_ZBAR_URL',)
_MCHEHAB_ZBAR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MCHEHAB_ZBAR_ENDPOINT = _val
        break
_MCHEHAB_ZBAR_AVAILABLE = bool(_MCHEHAB_ZBAR_ENDPOINT)
_MCHEHAB_ZBAR_IMPORT_ERROR = None if _MCHEHAB_ZBAR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mchehab/zbar adapter"
)


_logger = logging.getLogger("oktimas.mchehab_zbar")


def is_mchehab_zbar_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MCHEHAB_ZBAR_AVAILABLE


def mchehab_zbar_memory_add(text: str, namespace: str = "mchehab_zbar") -> str:
    """Store a note in the OKTIMAS memory layer under the mchehab/zbar namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mchehab_zbar_memory_search(query: str, namespace: str = "mchehab_zbar", k: int = 3) -> list:
    """Search OKTIMAS memory for mchehab/zbar notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mchehab_zbar_get_info() -> dict:
    """Return mchehab/zbar integration info for discovery/registry."""
    return {
        "name": "mchehab/zbar",
        "repo": "https://github.com/mchehab/zbar",
        "license": "unverified",
        "kind": "adapter",
        "available": _MCHEHAB_ZBAR_AVAILABLE,
        "load_error": _MCHEHAB_ZBAR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mchehab_zbar_available",
            "mchehab_zbar_memory_add",
            "mchehab_zbar_memory_search",
        ],
    }


__all__ = [
    "is_mchehab_zbar_available",
    "mchehab_zbar_memory_add",
    "mchehab_zbar_memory_search",
    "mchehab_zbar_get_info",
]

if _MCHEHAB_ZBAR_AVAILABLE:
    _logger.info("mchehab/zbar adapter configured")
else:
    _logger.debug("mchehab/zbar adapter not configured")
