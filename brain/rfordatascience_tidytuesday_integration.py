"""rfordatascience/tidytuesday integration for OKTIMAS.

rfordatascience/tidytuesday (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rfordatascience/tidytuesday

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RFORDATASCIENCE_TIDYTUESDAY_URL',)
_RFORDATASCIENCE_TIDYTUESDAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RFORDATASCIENCE_TIDYTUESDAY_ENDPOINT = _val
        break
_RFORDATASCIENCE_TIDYTUESDAY_AVAILABLE = bool(_RFORDATASCIENCE_TIDYTUESDAY_ENDPOINT)
_RFORDATASCIENCE_TIDYTUESDAY_IMPORT_ERROR = None if _RFORDATASCIENCE_TIDYTUESDAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rfordatascience/tidytuesday adapter"
)


_logger = logging.getLogger("oktimas.rfordatascience_tidytuesday")


def is_rfordatascience_tidytuesday_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RFORDATASCIENCE_TIDYTUESDAY_AVAILABLE


def rfordatascience_tidytuesday_memory_add(text: str, namespace: str = "rfordatascience_tidytuesday") -> str:
    """Store a note in the OKTIMAS memory layer under the rfordatascience/tidytuesday namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rfordatascience_tidytuesday_memory_search(query: str, namespace: str = "rfordatascience_tidytuesday", k: int = 3) -> list:
    """Search OKTIMAS memory for rfordatascience/tidytuesday notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rfordatascience_tidytuesday_get_info() -> dict:
    """Return rfordatascience/tidytuesday integration info for discovery/registry."""
    return {
        "name": "rfordatascience/tidytuesday",
        "repo": "https://github.com/rfordatascience/tidytuesday",
        "license": "unverified",
        "kind": "adapter",
        "available": _RFORDATASCIENCE_TIDYTUESDAY_AVAILABLE,
        "load_error": _RFORDATASCIENCE_TIDYTUESDAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rfordatascience_tidytuesday_available",
            "rfordatascience_tidytuesday_memory_add",
            "rfordatascience_tidytuesday_memory_search",
        ],
    }


__all__ = [
    "is_rfordatascience_tidytuesday_available",
    "rfordatascience_tidytuesday_memory_add",
    "rfordatascience_tidytuesday_memory_search",
    "rfordatascience_tidytuesday_get_info",
]

if _RFORDATASCIENCE_TIDYTUESDAY_AVAILABLE:
    _logger.info("rfordatascience/tidytuesday adapter configured")
else:
    _logger.debug("rfordatascience/tidytuesday adapter not configured")
