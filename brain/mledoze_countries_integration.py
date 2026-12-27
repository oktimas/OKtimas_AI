"""mledoze/countries integration for OKTIMAS.

mledoze/countries (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mledoze/countries

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MLEDOZE_COUNTRIES_URL',)
_MLEDOZE_COUNTRIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MLEDOZE_COUNTRIES_ENDPOINT = _val
        break
_MLEDOZE_COUNTRIES_AVAILABLE = bool(_MLEDOZE_COUNTRIES_ENDPOINT)
_MLEDOZE_COUNTRIES_IMPORT_ERROR = None if _MLEDOZE_COUNTRIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mledoze/countries adapter"
)


_logger = logging.getLogger("oktimas.mledoze_countries")


def is_mledoze_countries_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MLEDOZE_COUNTRIES_AVAILABLE


def mledoze_countries_memory_add(text: str, namespace: str = "mledoze_countries") -> str:
    """Store a note in the OKTIMAS memory layer under the mledoze/countries namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mledoze_countries_memory_search(query: str, namespace: str = "mledoze_countries", k: int = 3) -> list:
    """Search OKTIMAS memory for mledoze/countries notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mledoze_countries_get_info() -> dict:
    """Return mledoze/countries integration info for discovery/registry."""
    return {
        "name": "mledoze/countries",
        "repo": "https://github.com/mledoze/countries",
        "license": "unverified",
        "kind": "adapter",
        "available": _MLEDOZE_COUNTRIES_AVAILABLE,
        "load_error": _MLEDOZE_COUNTRIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mledoze_countries_available",
            "mledoze_countries_memory_add",
            "mledoze_countries_memory_search",
        ],
    }


__all__ = [
    "is_mledoze_countries_available",
    "mledoze_countries_memory_add",
    "mledoze_countries_memory_search",
    "mledoze_countries_get_info",
]

if _MLEDOZE_COUNTRIES_AVAILABLE:
    _logger.info("mledoze/countries adapter configured")
else:
    _logger.debug("mledoze/countries adapter not configured")
