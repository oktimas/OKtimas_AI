"""fisharebest/webtrees integration for OKTIMAS.

fisharebest/webtrees (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fisharebest/webtrees

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FISHAREBEST_WEBTREES_URL',)
_FISHAREBEST_WEBTREES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FISHAREBEST_WEBTREES_ENDPOINT = _val
        break
_FISHAREBEST_WEBTREES_AVAILABLE = bool(_FISHAREBEST_WEBTREES_ENDPOINT)
_FISHAREBEST_WEBTREES_IMPORT_ERROR = None if _FISHAREBEST_WEBTREES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fisharebest/webtrees adapter"
)


_logger = logging.getLogger("oktimas.fisharebest_webtrees")


def is_fisharebest_webtrees_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FISHAREBEST_WEBTREES_AVAILABLE


def fisharebest_webtrees_memory_add(text: str, namespace: str = "fisharebest_webtrees") -> str:
    """Store a note in the OKTIMAS memory layer under the fisharebest/webtrees namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fisharebest_webtrees_memory_search(query: str, namespace: str = "fisharebest_webtrees", k: int = 3) -> list:
    """Search OKTIMAS memory for fisharebest/webtrees notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fisharebest_webtrees_get_info() -> dict:
    """Return fisharebest/webtrees integration info for discovery/registry."""
    return {
        "name": "fisharebest/webtrees",
        "repo": "https://github.com/fisharebest/webtrees",
        "license": "unverified",
        "kind": "adapter",
        "available": _FISHAREBEST_WEBTREES_AVAILABLE,
        "load_error": _FISHAREBEST_WEBTREES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fisharebest_webtrees_available",
            "fisharebest_webtrees_memory_add",
            "fisharebest_webtrees_memory_search",
        ],
    }


__all__ = [
    "is_fisharebest_webtrees_available",
    "fisharebest_webtrees_memory_add",
    "fisharebest_webtrees_memory_search",
    "fisharebest_webtrees_get_info",
]

if _FISHAREBEST_WEBTREES_AVAILABLE:
    _logger.info("fisharebest/webtrees adapter configured")
else:
    _logger.debug("fisharebest/webtrees adapter not configured")
