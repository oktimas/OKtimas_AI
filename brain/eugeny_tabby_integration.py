"""tabby integration for OKTIMAS.

tabby (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eugeny/tabby

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EUGENY_TABBY_URL',)
_EUGENY_TABBY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EUGENY_TABBY_ENDPOINT = _val
        break
_EUGENY_TABBY_AVAILABLE = bool(_EUGENY_TABBY_ENDPOINT)
_EUGENY_TABBY_IMPORT_ERROR = None if _EUGENY_TABBY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tabby adapter"
)


_logger = logging.getLogger("oktimas.eugeny_tabby")


def is_eugeny_tabby_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EUGENY_TABBY_AVAILABLE


def eugeny_tabby_memory_add(text: str, namespace: str = "eugeny_tabby") -> str:
    """Store a note in the OKTIMAS memory layer under the tabby namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def eugeny_tabby_memory_search(query: str, namespace: str = "eugeny_tabby", k: int = 3) -> list:
    """Search OKTIMAS memory for tabby notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def eugeny_tabby_get_info() -> dict:
    """Return tabby integration info for discovery/registry."""
    return {
        "name": "tabby",
        "repo": "https://github.com/eugeny/tabby",
        "license": "MIT",
        "kind": "adapter",
        "available": _EUGENY_TABBY_AVAILABLE,
        "load_error": _EUGENY_TABBY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_eugeny_tabby_available",
            "eugeny_tabby_memory_add",
            "eugeny_tabby_memory_search",
        ],
    }


__all__ = [
    "is_eugeny_tabby_available",
    "eugeny_tabby_memory_add",
    "eugeny_tabby_memory_search",
    "eugeny_tabby_get_info",
]

if _EUGENY_TABBY_AVAILABLE:
    _logger.info("tabby adapter configured")
else:
    _logger.debug("tabby adapter not configured")
