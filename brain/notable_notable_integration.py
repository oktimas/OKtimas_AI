"""notable/notable integration for OKTIMAS.

notable/notable (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/notable/notable

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOTABLE_NOTABLE_URL',)
_NOTABLE_NOTABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOTABLE_NOTABLE_ENDPOINT = _val
        break
_NOTABLE_NOTABLE_AVAILABLE = bool(_NOTABLE_NOTABLE_ENDPOINT)
_NOTABLE_NOTABLE_IMPORT_ERROR = None if _NOTABLE_NOTABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the notable/notable adapter"
)


_logger = logging.getLogger("oktimas.notable_notable")


def is_notable_notable_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOTABLE_NOTABLE_AVAILABLE


def notable_notable_memory_add(text: str, namespace: str = "notable_notable") -> str:
    """Store a note in the OKTIMAS memory layer under the notable/notable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def notable_notable_memory_search(query: str, namespace: str = "notable_notable", k: int = 3) -> list:
    """Search OKTIMAS memory for notable/notable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def notable_notable_get_info() -> dict:
    """Return notable/notable integration info for discovery/registry."""
    return {
        "name": "notable/notable",
        "repo": "https://github.com/notable/notable",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOTABLE_NOTABLE_AVAILABLE,
        "load_error": _NOTABLE_NOTABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_notable_notable_available",
            "notable_notable_memory_add",
            "notable_notable_memory_search",
        ],
    }


__all__ = [
    "is_notable_notable_available",
    "notable_notable_memory_add",
    "notable_notable_memory_search",
    "notable_notable_get_info",
]

if _NOTABLE_NOTABLE_AVAILABLE:
    _logger.info("notable/notable adapter configured")
else:
    _logger.debug("notable/notable adapter not configured")
