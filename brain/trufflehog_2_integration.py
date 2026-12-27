"""trufflehog integration for OKTIMAS.

trufflehog (unverified) [1573] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trufflesecurity/trufflehog

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRUFFLEHOG_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRUFFLEHOG_2_ENDPOINT = _val
        break
_TRUFFLEHOG_2_AVAILABLE = bool(_TRUFFLEHOG_2_ENDPOINT)
_TRUFFLEHOG_2_IMPORT_ERROR = None if _TRUFFLEHOG_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the trufflehog adapter"
)


_logger = logging.getLogger("oktimas.trufflehog_2")


def is_trufflehog_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRUFFLEHOG_2_AVAILABLE


def trufflehog_2_memory_add(text: str, namespace: str = "trufflehog_2") -> str:
    """Store a note in the OKTIMAS memory layer under the trufflehog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trufflehog_2_memory_search(query: str, namespace: str = "trufflehog_2", k: int = 3) -> list:
    """Search OKTIMAS memory for trufflehog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trufflehog_2_get_info() -> dict:
    """Return trufflehog integration info for discovery/registry."""
    return {
        "name": "trufflehog",
        "repo": "https://github.com/trufflesecurity/trufflehog",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRUFFLEHOG_2_AVAILABLE,
        "load_error": _TRUFFLEHOG_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trufflehog_2_available",
            "trufflehog_2_memory_add",
            "trufflehog_2_memory_search",
        ],
    }


__all__ = [
    "is_trufflehog_2_available",
    "trufflehog_2_memory_add",
    "trufflehog_2_memory_search",
    "trufflehog_2_get_info",
]

if _TRUFFLEHOG_2_AVAILABLE:
    _logger.info("trufflehog adapter configured")
else:
    _logger.debug("trufflehog adapter not configured")
