"""NGBoost integration for OKTIMAS.

NGBoost (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stanfordmlgroup/ngboost

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NGBOOST_URL',)
_NGBOOST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NGBOOST_ENDPOINT = _val
        break
_NGBOOST_AVAILABLE = bool(_NGBOOST_ENDPOINT)
_NGBOOST_IMPORT_ERROR = None if _NGBOOST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NGBoost adapter"
)


_logger = logging.getLogger("oktimas.ngboost")


def is_ngboost_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NGBOOST_AVAILABLE


def ngboost_memory_add(text: str, namespace: str = "ngboost") -> str:
    """Store a note in the OKTIMAS memory layer under the NGBoost namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ngboost_memory_search(query: str, namespace: str = "ngboost", k: int = 3) -> list:
    """Search OKTIMAS memory for NGBoost notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ngboost_get_info() -> dict:
    """Return NGBoost integration info for discovery/registry."""
    return {
        "name": "NGBoost",
        "repo": "https://github.com/stanfordmlgroup/ngboost",
        "license": "unverified",
        "kind": "adapter",
        "available": _NGBOOST_AVAILABLE,
        "load_error": _NGBOOST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ngboost_available",
            "ngboost_memory_add",
            "ngboost_memory_search",
        ],
    }


__all__ = [
    "is_ngboost_available",
    "ngboost_memory_add",
    "ngboost_memory_search",
    "ngboost_get_info",
]

if _NGBOOST_AVAILABLE:
    _logger.info("NGBoost adapter configured")
else:
    _logger.debug("NGBoost adapter not configured")
