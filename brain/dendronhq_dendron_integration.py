"""dendronhq/dendron integration for OKTIMAS.

dendronhq/dendron (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/dendronhq/dendron

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DENDRONHQ_DENDRON_URL',)
_DENDRONHQ_DENDRON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DENDRONHQ_DENDRON_ENDPOINT = _val
        break
_DENDRONHQ_DENDRON_AVAILABLE = bool(_DENDRONHQ_DENDRON_ENDPOINT)
_DENDRONHQ_DENDRON_IMPORT_ERROR = None if _DENDRONHQ_DENDRON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dendronhq/dendron adapter"
)


_logger = logging.getLogger("oktimas.dendronhq_dendron")


def is_dendronhq_dendron_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DENDRONHQ_DENDRON_AVAILABLE


def dendronhq_dendron_memory_add(text: str, namespace: str = "dendronhq_dendron") -> str:
    """Store a note in the OKTIMAS memory layer under the dendronhq/dendron namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dendronhq_dendron_memory_search(query: str, namespace: str = "dendronhq_dendron", k: int = 3) -> list:
    """Search OKTIMAS memory for dendronhq/dendron notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dendronhq_dendron_get_info() -> dict:
    """Return dendronhq/dendron integration info for discovery/registry."""
    return {
        "name": "dendronhq/dendron",
        "repo": "https://github.com/dendronhq/dendron",
        "license": "unverified",
        "kind": "adapter",
        "available": _DENDRONHQ_DENDRON_AVAILABLE,
        "load_error": _DENDRONHQ_DENDRON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dendronhq_dendron_available",
            "dendronhq_dendron_memory_add",
            "dendronhq_dendron_memory_search",
        ],
    }


__all__ = [
    "is_dendronhq_dendron_available",
    "dendronhq_dendron_memory_add",
    "dendronhq_dendron_memory_search",
    "dendronhq_dendron_get_info",
]

if _DENDRONHQ_DENDRON_AVAILABLE:
    _logger.info("dendronhq/dendron adapter configured")
else:
    _logger.debug("dendronhq/dendron adapter not configured")
