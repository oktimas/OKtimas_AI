"""human-essentials/human-essentials integration for OKTIMAS.

human-essentials/human-essentials (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/human-essentials/human-essentials

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_URL',)
_HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_ENDPOINT = _val
        break
_HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_AVAILABLE = bool(_HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_ENDPOINT)
_HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_IMPORT_ERROR = None if _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the human-essentials/human-essentials adapter"
)


_logger = logging.getLogger("oktimas.human_essentials_human_essentials")


def is_human_essentials_human_essentials_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_AVAILABLE


def human_essentials_human_essentials_memory_add(text: str, namespace: str = "human_essentials_human_essentials") -> str:
    """Store a note in the OKTIMAS memory layer under the human-essentials/human-essentials namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def human_essentials_human_essentials_memory_search(query: str, namespace: str = "human_essentials_human_essentials", k: int = 3) -> list:
    """Search OKTIMAS memory for human-essentials/human-essentials notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def human_essentials_human_essentials_get_info() -> dict:
    """Return human-essentials/human-essentials integration info for discovery/registry."""
    return {
        "name": "human-essentials/human-essentials",
        "repo": "https://github.com/human-essentials/human-essentials",
        "license": "unverified",
        "kind": "adapter",
        "available": _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_AVAILABLE,
        "load_error": _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_human_essentials_human_essentials_available",
            "human_essentials_human_essentials_memory_add",
            "human_essentials_human_essentials_memory_search",
        ],
    }


__all__ = [
    "is_human_essentials_human_essentials_available",
    "human_essentials_human_essentials_memory_add",
    "human_essentials_human_essentials_memory_search",
    "human_essentials_human_essentials_get_info",
]

if _HUMAN_ESSENTIALS_HUMAN_ESSENTIALS_AVAILABLE:
    _logger.info("human-essentials/human-essentials adapter configured")
else:
    _logger.debug("human-essentials/human-essentials adapter not configured")
