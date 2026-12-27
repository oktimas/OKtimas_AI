"""meedan/check-api integration for OKTIMAS.

meedan/check-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/meedan/check-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MEEDAN_CHECK_API_URL',)
_MEEDAN_CHECK_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MEEDAN_CHECK_API_ENDPOINT = _val
        break
_MEEDAN_CHECK_API_AVAILABLE = bool(_MEEDAN_CHECK_API_ENDPOINT)
_MEEDAN_CHECK_API_IMPORT_ERROR = None if _MEEDAN_CHECK_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the meedan/check-api adapter"
)


_logger = logging.getLogger("oktimas.meedan_check_api")


def is_meedan_check_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MEEDAN_CHECK_API_AVAILABLE


def meedan_check_api_memory_add(text: str, namespace: str = "meedan_check_api") -> str:
    """Store a note in the OKTIMAS memory layer under the meedan/check-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def meedan_check_api_memory_search(query: str, namespace: str = "meedan_check_api", k: int = 3) -> list:
    """Search OKTIMAS memory for meedan/check-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def meedan_check_api_get_info() -> dict:
    """Return meedan/check-api integration info for discovery/registry."""
    return {
        "name": "meedan/check-api",
        "repo": "https://github.com/meedan/check-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _MEEDAN_CHECK_API_AVAILABLE,
        "load_error": _MEEDAN_CHECK_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_meedan_check_api_available",
            "meedan_check_api_memory_add",
            "meedan_check_api_memory_search",
        ],
    }


__all__ = [
    "is_meedan_check_api_available",
    "meedan_check_api_memory_add",
    "meedan_check_api_memory_search",
    "meedan_check_api_get_info",
]

if _MEEDAN_CHECK_API_AVAILABLE:
    _logger.info("meedan/check-api adapter configured")
else:
    _logger.debug("meedan/check-api adapter not configured")
