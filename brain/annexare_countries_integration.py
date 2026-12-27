"""annexare/Countries integration for OKTIMAS.

annexare/Countries (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/annexare/Countries

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANNEXARE_COUNTRIES_URL',)
_ANNEXARE_COUNTRIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANNEXARE_COUNTRIES_ENDPOINT = _val
        break
_ANNEXARE_COUNTRIES_AVAILABLE = bool(_ANNEXARE_COUNTRIES_ENDPOINT)
_ANNEXARE_COUNTRIES_IMPORT_ERROR = None if _ANNEXARE_COUNTRIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the annexare/Countries adapter"
)


_logger = logging.getLogger("oktimas.annexare_countries")


def is_annexare_countries_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANNEXARE_COUNTRIES_AVAILABLE


def annexare_countries_memory_add(text: str, namespace: str = "annexare_countries") -> str:
    """Store a note in the OKTIMAS memory layer under the annexare/Countries namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def annexare_countries_memory_search(query: str, namespace: str = "annexare_countries", k: int = 3) -> list:
    """Search OKTIMAS memory for annexare/Countries notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def annexare_countries_get_info() -> dict:
    """Return annexare/Countries integration info for discovery/registry."""
    return {
        "name": "annexare/Countries",
        "repo": "https://github.com/annexare/Countries",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANNEXARE_COUNTRIES_AVAILABLE,
        "load_error": _ANNEXARE_COUNTRIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_annexare_countries_available",
            "annexare_countries_memory_add",
            "annexare_countries_memory_search",
        ],
    }


__all__ = [
    "is_annexare_countries_available",
    "annexare_countries_memory_add",
    "annexare_countries_memory_search",
    "annexare_countries_get_info",
]

if _ANNEXARE_COUNTRIES_AVAILABLE:
    _logger.info("annexare/Countries adapter configured")
else:
    _logger.debug("annexare/Countries adapter not configured")
