"""whodb integration for OKTIMAS.

whodb (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/clidey/whodb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WHODB_URL',)
_WHODB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WHODB_ENDPOINT = _val
        break
_WHODB_AVAILABLE = bool(_WHODB_ENDPOINT)
_WHODB_IMPORT_ERROR = None if _WHODB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the whodb adapter"
)


_logger = logging.getLogger("oktimas.whodb")


def is_whodb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WHODB_AVAILABLE


def whodb_memory_add(text: str, namespace: str = "whodb") -> str:
    """Store a note in the OKTIMAS memory layer under the whodb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def whodb_memory_search(query: str, namespace: str = "whodb", k: int = 3) -> list:
    """Search OKTIMAS memory for whodb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def whodb_get_info() -> dict:
    """Return whodb integration info for discovery/registry."""
    return {
        "name": "whodb",
        "repo": "https://github.com/clidey/whodb",
        "license": "unverified",
        "kind": "adapter",
        "available": _WHODB_AVAILABLE,
        "load_error": _WHODB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_whodb_available",
            "whodb_memory_add",
            "whodb_memory_search",
        ],
    }


__all__ = [
    "is_whodb_available",
    "whodb_memory_add",
    "whodb_memory_search",
    "whodb_get_info",
]

if _WHODB_AVAILABLE:
    _logger.info("whodb adapter configured")
else:
    _logger.debug("whodb adapter not configured")
