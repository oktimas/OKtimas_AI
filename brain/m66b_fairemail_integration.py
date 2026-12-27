"""M66B/FairEmail integration for OKTIMAS.

M66B/FairEmail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/M66B/FairEmail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('M66B_FAIREMAIL_URL',)
_M66B_FAIREMAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _M66B_FAIREMAIL_ENDPOINT = _val
        break
_M66B_FAIREMAIL_AVAILABLE = bool(_M66B_FAIREMAIL_ENDPOINT)
_M66B_FAIREMAIL_IMPORT_ERROR = None if _M66B_FAIREMAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the M66B/FairEmail adapter"
)


_logger = logging.getLogger("oktimas.m66b_fairemail")


def is_m66b_fairemail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _M66B_FAIREMAIL_AVAILABLE


def m66b_fairemail_memory_add(text: str, namespace: str = "m66b_fairemail") -> str:
    """Store a note in the OKTIMAS memory layer under the M66B/FairEmail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def m66b_fairemail_memory_search(query: str, namespace: str = "m66b_fairemail", k: int = 3) -> list:
    """Search OKTIMAS memory for M66B/FairEmail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def m66b_fairemail_get_info() -> dict:
    """Return M66B/FairEmail integration info for discovery/registry."""
    return {
        "name": "M66B/FairEmail",
        "repo": "https://github.com/M66B/FairEmail",
        "license": "unverified",
        "kind": "adapter",
        "available": _M66B_FAIREMAIL_AVAILABLE,
        "load_error": _M66B_FAIREMAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_m66b_fairemail_available",
            "m66b_fairemail_memory_add",
            "m66b_fairemail_memory_search",
        ],
    }


__all__ = [
    "is_m66b_fairemail_available",
    "m66b_fairemail_memory_add",
    "m66b_fairemail_memory_search",
    "m66b_fairemail_get_info",
]

if _M66B_FAIREMAIL_AVAILABLE:
    _logger.info("M66B/FairEmail adapter configured")
else:
    _logger.debug("M66B/FairEmail adapter not configured")
