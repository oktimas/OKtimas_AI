"""ponytail integration for OKTIMAS.

ponytail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dietrichgebert/ponytail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PONYTAIL_URL',)
_PONYTAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PONYTAIL_ENDPOINT = _val
        break
_PONYTAIL_AVAILABLE = bool(_PONYTAIL_ENDPOINT)
_PONYTAIL_IMPORT_ERROR = None if _PONYTAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ponytail adapter"
)


_logger = logging.getLogger("oktimas.ponytail")


def is_ponytail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PONYTAIL_AVAILABLE


def ponytail_memory_add(text: str, namespace: str = "ponytail") -> str:
    """Store a note in the OKTIMAS memory layer under the ponytail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ponytail_memory_search(query: str, namespace: str = "ponytail", k: int = 3) -> list:
    """Search OKTIMAS memory for ponytail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ponytail_get_info() -> dict:
    """Return ponytail integration info for discovery/registry."""
    return {
        "name": "ponytail",
        "repo": "https://github.com/dietrichgebert/ponytail",
        "license": "unverified",
        "kind": "adapter",
        "available": _PONYTAIL_AVAILABLE,
        "load_error": _PONYTAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ponytail_available",
            "ponytail_memory_add",
            "ponytail_memory_search",
        ],
    }


__all__ = [
    "is_ponytail_available",
    "ponytail_memory_add",
    "ponytail_memory_search",
    "ponytail_get_info",
]

if _PONYTAIL_AVAILABLE:
    _logger.info("ponytail adapter configured")
else:
    _logger.debug("ponytail adapter not configured")
