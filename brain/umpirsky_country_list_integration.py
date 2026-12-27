"""umpirsky/country-list integration for OKTIMAS.

umpirsky/country-list (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/umpirsky/country-list

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UMPIRSKY_COUNTRY_LIST_URL',)
_UMPIRSKY_COUNTRY_LIST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UMPIRSKY_COUNTRY_LIST_ENDPOINT = _val
        break
_UMPIRSKY_COUNTRY_LIST_AVAILABLE = bool(_UMPIRSKY_COUNTRY_LIST_ENDPOINT)
_UMPIRSKY_COUNTRY_LIST_IMPORT_ERROR = None if _UMPIRSKY_COUNTRY_LIST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the umpirsky/country-list adapter"
)


_logger = logging.getLogger("oktimas.umpirsky_country_list")


def is_umpirsky_country_list_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UMPIRSKY_COUNTRY_LIST_AVAILABLE


def umpirsky_country_list_memory_add(text: str, namespace: str = "umpirsky_country_list") -> str:
    """Store a note in the OKTIMAS memory layer under the umpirsky/country-list namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def umpirsky_country_list_memory_search(query: str, namespace: str = "umpirsky_country_list", k: int = 3) -> list:
    """Search OKTIMAS memory for umpirsky/country-list notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def umpirsky_country_list_get_info() -> dict:
    """Return umpirsky/country-list integration info for discovery/registry."""
    return {
        "name": "umpirsky/country-list",
        "repo": "https://github.com/umpirsky/country-list",
        "license": "unverified",
        "kind": "adapter",
        "available": _UMPIRSKY_COUNTRY_LIST_AVAILABLE,
        "load_error": _UMPIRSKY_COUNTRY_LIST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_umpirsky_country_list_available",
            "umpirsky_country_list_memory_add",
            "umpirsky_country_list_memory_search",
        ],
    }


__all__ = [
    "is_umpirsky_country_list_available",
    "umpirsky_country_list_memory_add",
    "umpirsky_country_list_memory_search",
    "umpirsky_country_list_get_info",
]

if _UMPIRSKY_COUNTRY_LIST_AVAILABLE:
    _logger.info("umpirsky/country-list adapter configured")
else:
    _logger.debug("umpirsky/country-list adapter not configured")
