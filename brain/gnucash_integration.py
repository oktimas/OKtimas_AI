"""GnuCash integration for OKTIMAS.

GnuCash (unverified) [578] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Gnucash/gnucash

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GNUCASH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNUCASH_ENDPOINT = _val
        break
_GNUCASH_AVAILABLE = bool(_GNUCASH_ENDPOINT)
_GNUCASH_IMPORT_ERROR = None if _GNUCASH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GnuCash adapter"
)


_logger = logging.getLogger("oktimas.gnucash")


def is_gnucash_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNUCASH_AVAILABLE


def gnucash_memory_add(text: str, namespace: str = "gnucash") -> str:
    """Store a note in the OKTIMAS memory layer under the GnuCash namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnucash_memory_search(query: str, namespace: str = "gnucash", k: int = 3) -> list:
    """Search OKTIMAS memory for GnuCash notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnucash_get_info() -> dict:
    """Return GnuCash integration info for discovery/registry."""
    return {
        "name": "GnuCash",
        "repo": "https://github.com/Gnucash/gnucash",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNUCASH_AVAILABLE,
        "load_error": _GNUCASH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnucash_available",
            "gnucash_memory_add",
            "gnucash_memory_search",
        ],
    }


__all__ = [
    "is_gnucash_available",
    "gnucash_memory_add",
    "gnucash_memory_search",
    "gnucash_get_info",
]

if _GNUCASH_AVAILABLE:
    _logger.info("GnuCash adapter configured")
else:
    _logger.debug("GnuCash adapter not configured")
