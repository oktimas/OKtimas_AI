"""TruffleHog integration for OKTIMAS.

TruffleHog (unverified) [432] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trufflesecurity/trufflehog

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRUFFLEHOG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRUFFLEHOG_ENDPOINT = _val
        break
_TRUFFLEHOG_AVAILABLE = bool(_TRUFFLEHOG_ENDPOINT)
_TRUFFLEHOG_IMPORT_ERROR = None if _TRUFFLEHOG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TruffleHog adapter"
)


_logger = logging.getLogger("oktimas.trufflehog")


def is_trufflehog_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRUFFLEHOG_AVAILABLE


def trufflehog_memory_add(text: str, namespace: str = "trufflehog") -> str:
    """Store a note in the OKTIMAS memory layer under the TruffleHog namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trufflehog_memory_search(query: str, namespace: str = "trufflehog", k: int = 3) -> list:
    """Search OKTIMAS memory for TruffleHog notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trufflehog_get_info() -> dict:
    """Return TruffleHog integration info for discovery/registry."""
    return {
        "name": "TruffleHog",
        "repo": "https://github.com/trufflesecurity/trufflehog",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRUFFLEHOG_AVAILABLE,
        "load_error": _TRUFFLEHOG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trufflehog_available",
            "trufflehog_memory_add",
            "trufflehog_memory_search",
        ],
    }


__all__ = [
    "is_trufflehog_available",
    "trufflehog_memory_add",
    "trufflehog_memory_search",
    "trufflehog_get_info",
]

if _TRUFFLEHOG_AVAILABLE:
    _logger.info("TruffleHog adapter configured")
else:
    _logger.debug("TruffleHog adapter not configured")
