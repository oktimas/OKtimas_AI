"""ABIDES integration for OKTIMAS.

ABIDES (unverified) [511] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jpmorganchase/abides-jpmc-public

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ABIDES_URL',)
_ABIDES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ABIDES_ENDPOINT = _val
        break
_ABIDES_AVAILABLE = bool(_ABIDES_ENDPOINT)
_ABIDES_IMPORT_ERROR = None if _ABIDES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ABIDES adapter"
)


_logger = logging.getLogger("oktimas.abides")


def is_abides_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ABIDES_AVAILABLE


def abides_memory_add(text: str, namespace: str = "abides") -> str:
    """Store a note in the OKTIMAS memory layer under the ABIDES namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def abides_memory_search(query: str, namespace: str = "abides", k: int = 3) -> list:
    """Search OKTIMAS memory for ABIDES notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def abides_get_info() -> dict:
    """Return ABIDES integration info for discovery/registry."""
    return {
        "name": "ABIDES",
        "repo": "https://github.com/jpmorganchase/abides-jpmc-public",
        "license": "unverified",
        "kind": "adapter",
        "available": _ABIDES_AVAILABLE,
        "load_error": _ABIDES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_abides_available",
            "abides_memory_add",
            "abides_memory_search",
        ],
    }


__all__ = [
    "is_abides_available",
    "abides_memory_add",
    "abides_memory_search",
    "abides_get_info",
]

if _ABIDES_AVAILABLE:
    _logger.info("ABIDES adapter configured")
else:
    _logger.debug("ABIDES adapter not configured")
