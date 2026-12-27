"""phpList/phplist3 integration for OKTIMAS.

phpList/phplist3 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phpList/phplist3

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHPLIST_PHPLIST3_URL',)
_PHPLIST_PHPLIST3_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHPLIST_PHPLIST3_ENDPOINT = _val
        break
_PHPLIST_PHPLIST3_AVAILABLE = bool(_PHPLIST_PHPLIST3_ENDPOINT)
_PHPLIST_PHPLIST3_IMPORT_ERROR = None if _PHPLIST_PHPLIST3_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the phpList/phplist3 adapter"
)


_logger = logging.getLogger("oktimas.phplist_phplist3")


def is_phplist_phplist3_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHPLIST_PHPLIST3_AVAILABLE


def phplist_phplist3_memory_add(text: str, namespace: str = "phplist_phplist3") -> str:
    """Store a note in the OKTIMAS memory layer under the phpList/phplist3 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phplist_phplist3_memory_search(query: str, namespace: str = "phplist_phplist3", k: int = 3) -> list:
    """Search OKTIMAS memory for phpList/phplist3 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phplist_phplist3_get_info() -> dict:
    """Return phpList/phplist3 integration info for discovery/registry."""
    return {
        "name": "phpList/phplist3",
        "repo": "https://github.com/phpList/phplist3",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHPLIST_PHPLIST3_AVAILABLE,
        "load_error": _PHPLIST_PHPLIST3_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phplist_phplist3_available",
            "phplist_phplist3_memory_add",
            "phplist_phplist3_memory_search",
        ],
    }


__all__ = [
    "is_phplist_phplist3_available",
    "phplist_phplist3_memory_add",
    "phplist_phplist3_memory_search",
    "phplist_phplist3_get_info",
]

if _PHPLIST_PHPLIST3_AVAILABLE:
    _logger.info("phpList/phplist3 adapter configured")
else:
    _logger.debug("phpList/phplist3 adapter not configured")
