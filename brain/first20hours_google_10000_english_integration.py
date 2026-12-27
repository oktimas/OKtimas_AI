"""first20hours/google-10000-english integration for OKTIMAS.

first20hours/google-10000-english (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/first20hours/google-10000-english

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FIRST20HOURS_GOOGLE_10000_ENGLISH_URL',)
_FIRST20HOURS_GOOGLE_10000_ENGLISH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIRST20HOURS_GOOGLE_10000_ENGLISH_ENDPOINT = _val
        break
_FIRST20HOURS_GOOGLE_10000_ENGLISH_AVAILABLE = bool(_FIRST20HOURS_GOOGLE_10000_ENGLISH_ENDPOINT)
_FIRST20HOURS_GOOGLE_10000_ENGLISH_IMPORT_ERROR = None if _FIRST20HOURS_GOOGLE_10000_ENGLISH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the first20hours/google-10000-english adapter"
)


_logger = logging.getLogger("oktimas.first20hours_google_10000_english")


def is_first20hours_google_10000_english_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIRST20HOURS_GOOGLE_10000_ENGLISH_AVAILABLE


def first20hours_google_10000_english_memory_add(text: str, namespace: str = "first20hours_google_10000_english") -> str:
    """Store a note in the OKTIMAS memory layer under the first20hours/google-10000-english namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def first20hours_google_10000_english_memory_search(query: str, namespace: str = "first20hours_google_10000_english", k: int = 3) -> list:
    """Search OKTIMAS memory for first20hours/google-10000-english notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def first20hours_google_10000_english_get_info() -> dict:
    """Return first20hours/google-10000-english integration info for discovery/registry."""
    return {
        "name": "first20hours/google-10000-english",
        "repo": "https://github.com/first20hours/google-10000-english",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIRST20HOURS_GOOGLE_10000_ENGLISH_AVAILABLE,
        "load_error": _FIRST20HOURS_GOOGLE_10000_ENGLISH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_first20hours_google_10000_english_available",
            "first20hours_google_10000_english_memory_add",
            "first20hours_google_10000_english_memory_search",
        ],
    }


__all__ = [
    "is_first20hours_google_10000_english_available",
    "first20hours_google_10000_english_memory_add",
    "first20hours_google_10000_english_memory_search",
    "first20hours_google_10000_english_get_info",
]

if _FIRST20HOURS_GOOGLE_10000_ENGLISH_AVAILABLE:
    _logger.info("first20hours/google-10000-english adapter configured")
else:
    _logger.debug("first20hours/google-10000-english adapter not configured")
