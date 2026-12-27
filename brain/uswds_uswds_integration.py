"""uswds/uswds integration for OKTIMAS.

uswds/uswds (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/uswds/uswds

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('USWDS_USWDS_URL',)
_USWDS_USWDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _USWDS_USWDS_ENDPOINT = _val
        break
_USWDS_USWDS_AVAILABLE = bool(_USWDS_USWDS_ENDPOINT)
_USWDS_USWDS_IMPORT_ERROR = None if _USWDS_USWDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the uswds/uswds adapter"
)


_logger = logging.getLogger("oktimas.uswds_uswds")


def is_uswds_uswds_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _USWDS_USWDS_AVAILABLE


def uswds_uswds_memory_add(text: str, namespace: str = "uswds_uswds") -> str:
    """Store a note in the OKTIMAS memory layer under the uswds/uswds namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def uswds_uswds_memory_search(query: str, namespace: str = "uswds_uswds", k: int = 3) -> list:
    """Search OKTIMAS memory for uswds/uswds notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def uswds_uswds_get_info() -> dict:
    """Return uswds/uswds integration info for discovery/registry."""
    return {
        "name": "uswds/uswds",
        "repo": "https://github.com/uswds/uswds",
        "license": "unverified",
        "kind": "adapter",
        "available": _USWDS_USWDS_AVAILABLE,
        "load_error": _USWDS_USWDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_uswds_uswds_available",
            "uswds_uswds_memory_add",
            "uswds_uswds_memory_search",
        ],
    }


__all__ = [
    "is_uswds_uswds_available",
    "uswds_uswds_memory_add",
    "uswds_uswds_memory_search",
    "uswds_uswds_get_info",
]

if _USWDS_USWDS_AVAILABLE:
    _logger.info("uswds/uswds adapter configured")
else:
    _logger.debug("uswds/uswds adapter not configured")
