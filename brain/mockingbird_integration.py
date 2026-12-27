"""MockingBird integration for OKTIMAS.

MockingBird (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/babysor/MockingBird

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOCKINGBIRD_URL',)
_MOCKINGBIRD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOCKINGBIRD_ENDPOINT = _val
        break
_MOCKINGBIRD_AVAILABLE = bool(_MOCKINGBIRD_ENDPOINT)
_MOCKINGBIRD_IMPORT_ERROR = None if _MOCKINGBIRD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MockingBird adapter"
)


_logger = logging.getLogger("oktimas.mockingbird")


def is_mockingbird_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOCKINGBIRD_AVAILABLE


def mockingbird_memory_add(text: str, namespace: str = "mockingbird") -> str:
    """Store a note in the OKTIMAS memory layer under the MockingBird namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mockingbird_memory_search(query: str, namespace: str = "mockingbird", k: int = 3) -> list:
    """Search OKTIMAS memory for MockingBird notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mockingbird_get_info() -> dict:
    """Return MockingBird integration info for discovery/registry."""
    return {
        "name": "MockingBird",
        "repo": "https://github.com/babysor/MockingBird",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOCKINGBIRD_AVAILABLE,
        "load_error": _MOCKINGBIRD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mockingbird_available",
            "mockingbird_memory_add",
            "mockingbird_memory_search",
        ],
    }


__all__ = [
    "is_mockingbird_available",
    "mockingbird_memory_add",
    "mockingbird_memory_search",
    "mockingbird_get_info",
]

if _MOCKINGBIRD_AVAILABLE:
    _logger.info("MockingBird adapter configured")
else:
    _logger.debug("MockingBird adapter not configured")
