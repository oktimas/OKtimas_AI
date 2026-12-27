"""fawazahmed0/hadith-api integration for OKTIMAS.

fawazahmed0/hadith-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fawazahmed0/hadith-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FAWAZAHMED0_HADITH_API_URL',)
_FAWAZAHMED0_HADITH_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FAWAZAHMED0_HADITH_API_ENDPOINT = _val
        break
_FAWAZAHMED0_HADITH_API_AVAILABLE = bool(_FAWAZAHMED0_HADITH_API_ENDPOINT)
_FAWAZAHMED0_HADITH_API_IMPORT_ERROR = None if _FAWAZAHMED0_HADITH_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fawazahmed0/hadith-api adapter"
)


_logger = logging.getLogger("oktimas.fawazahmed0_hadith_api")


def is_fawazahmed0_hadith_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FAWAZAHMED0_HADITH_API_AVAILABLE


def fawazahmed0_hadith_api_memory_add(text: str, namespace: str = "fawazahmed0_hadith_api") -> str:
    """Store a note in the OKTIMAS memory layer under the fawazahmed0/hadith-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fawazahmed0_hadith_api_memory_search(query: str, namespace: str = "fawazahmed0_hadith_api", k: int = 3) -> list:
    """Search OKTIMAS memory for fawazahmed0/hadith-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fawazahmed0_hadith_api_get_info() -> dict:
    """Return fawazahmed0/hadith-api integration info for discovery/registry."""
    return {
        "name": "fawazahmed0/hadith-api",
        "repo": "https://github.com/fawazahmed0/hadith-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _FAWAZAHMED0_HADITH_API_AVAILABLE,
        "load_error": _FAWAZAHMED0_HADITH_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fawazahmed0_hadith_api_available",
            "fawazahmed0_hadith_api_memory_add",
            "fawazahmed0_hadith_api_memory_search",
        ],
    }


__all__ = [
    "is_fawazahmed0_hadith_api_available",
    "fawazahmed0_hadith_api_memory_add",
    "fawazahmed0_hadith_api_memory_search",
    "fawazahmed0_hadith_api_get_info",
]

if _FAWAZAHMED0_HADITH_API_AVAILABLE:
    _logger.info("fawazahmed0/hadith-api adapter configured")
else:
    _logger.debug("fawazahmed0/hadith-api adapter not configured")
