"""SeleniumBase integration for OKTIMAS.

SeleniumBase (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/seleniumbase/seleniumbase

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SELENIUMBASE_URL',)
_SELENIUMBASE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SELENIUMBASE_ENDPOINT = _val
        break
_SELENIUMBASE_AVAILABLE = bool(_SELENIUMBASE_ENDPOINT)
_SELENIUMBASE_IMPORT_ERROR = None if _SELENIUMBASE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SeleniumBase adapter"
)


_logger = logging.getLogger("oktimas.seleniumbase")


def is_seleniumbase_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SELENIUMBASE_AVAILABLE


def seleniumbase_memory_add(text: str, namespace: str = "seleniumbase") -> str:
    """Store a note in the OKTIMAS memory layer under the SeleniumBase namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def seleniumbase_memory_search(query: str, namespace: str = "seleniumbase", k: int = 3) -> list:
    """Search OKTIMAS memory for SeleniumBase notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def seleniumbase_get_info() -> dict:
    """Return SeleniumBase integration info for discovery/registry."""
    return {
        "name": "SeleniumBase",
        "repo": "https://github.com/seleniumbase/seleniumbase",
        "license": "unverified",
        "kind": "adapter",
        "available": _SELENIUMBASE_AVAILABLE,
        "load_error": _SELENIUMBASE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_seleniumbase_available",
            "seleniumbase_memory_add",
            "seleniumbase_memory_search",
        ],
    }


__all__ = [
    "is_seleniumbase_available",
    "seleniumbase_memory_add",
    "seleniumbase_memory_search",
    "seleniumbase_get_info",
]

if _SELENIUMBASE_AVAILABLE:
    _logger.info("SeleniumBase adapter configured")
else:
    _logger.debug("SeleniumBase adapter not configured")
