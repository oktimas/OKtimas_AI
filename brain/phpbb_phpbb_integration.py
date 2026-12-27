"""phpbb/phpbb integration for OKTIMAS.

phpbb/phpbb (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phpbb/phpbb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHPBB_PHPBB_URL',)
_PHPBB_PHPBB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHPBB_PHPBB_ENDPOINT = _val
        break
_PHPBB_PHPBB_AVAILABLE = bool(_PHPBB_PHPBB_ENDPOINT)
_PHPBB_PHPBB_IMPORT_ERROR = None if _PHPBB_PHPBB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the phpbb/phpbb adapter"
)


_logger = logging.getLogger("oktimas.phpbb_phpbb")


def is_phpbb_phpbb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHPBB_PHPBB_AVAILABLE


def phpbb_phpbb_memory_add(text: str, namespace: str = "phpbb_phpbb") -> str:
    """Store a note in the OKTIMAS memory layer under the phpbb/phpbb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phpbb_phpbb_memory_search(query: str, namespace: str = "phpbb_phpbb", k: int = 3) -> list:
    """Search OKTIMAS memory for phpbb/phpbb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phpbb_phpbb_get_info() -> dict:
    """Return phpbb/phpbb integration info for discovery/registry."""
    return {
        "name": "phpbb/phpbb",
        "repo": "https://github.com/phpbb/phpbb",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHPBB_PHPBB_AVAILABLE,
        "load_error": _PHPBB_PHPBB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phpbb_phpbb_available",
            "phpbb_phpbb_memory_add",
            "phpbb_phpbb_memory_search",
        ],
    }


__all__ = [
    "is_phpbb_phpbb_available",
    "phpbb_phpbb_memory_add",
    "phpbb_phpbb_memory_search",
    "phpbb_phpbb_get_info",
]

if _PHPBB_PHPBB_AVAILABLE:
    _logger.info("phpbb/phpbb adapter configured")
else:
    _logger.debug("phpbb/phpbb adapter not configured")
