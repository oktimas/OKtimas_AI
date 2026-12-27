"""Golem Yagna integration for OKTIMAS.

Golem Yagna (unverified) [416] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/golemfactory/yagna

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOLEM_YAGNA_URL',)
_GOLEM_YAGNA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOLEM_YAGNA_ENDPOINT = _val
        break
_GOLEM_YAGNA_AVAILABLE = bool(_GOLEM_YAGNA_ENDPOINT)
_GOLEM_YAGNA_IMPORT_ERROR = None if _GOLEM_YAGNA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Golem Yagna adapter"
)


_logger = logging.getLogger("oktimas.golem_yagna")


def is_golem_yagna_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOLEM_YAGNA_AVAILABLE


def golem_yagna_memory_add(text: str, namespace: str = "golem_yagna") -> str:
    """Store a note in the OKTIMAS memory layer under the Golem Yagna namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def golem_yagna_memory_search(query: str, namespace: str = "golem_yagna", k: int = 3) -> list:
    """Search OKTIMAS memory for Golem Yagna notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def golem_yagna_get_info() -> dict:
    """Return Golem Yagna integration info for discovery/registry."""
    return {
        "name": "Golem Yagna",
        "repo": "https://github.com/golemfactory/yagna",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOLEM_YAGNA_AVAILABLE,
        "load_error": _GOLEM_YAGNA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_golem_yagna_available",
            "golem_yagna_memory_add",
            "golem_yagna_memory_search",
        ],
    }


__all__ = [
    "is_golem_yagna_available",
    "golem_yagna_memory_add",
    "golem_yagna_memory_search",
    "golem_yagna_get_info",
]

if _GOLEM_YAGNA_AVAILABLE:
    _logger.info("Golem Yagna adapter configured")
else:
    _logger.debug("Golem Yagna adapter not configured")
