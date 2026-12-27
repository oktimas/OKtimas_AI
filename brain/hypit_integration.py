"""hypit integration for OKTIMAS.

hypit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hypit-ai/hypit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HYPIT_URL',)
_HYPIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HYPIT_ENDPOINT = _val
        break
_HYPIT_AVAILABLE = bool(_HYPIT_ENDPOINT)
_HYPIT_IMPORT_ERROR = None if _HYPIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hypit adapter"
)


_logger = logging.getLogger("oktimas.hypit")


def is_hypit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HYPIT_AVAILABLE


def hypit_memory_add(text: str, namespace: str = "hypit") -> str:
    """Store a note in the OKTIMAS memory layer under the hypit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hypit_memory_search(query: str, namespace: str = "hypit", k: int = 3) -> list:
    """Search OKTIMAS memory for hypit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hypit_get_info() -> dict:
    """Return hypit integration info for discovery/registry."""
    return {
        "name": "hypit",
        "repo": "https://github.com/hypit-ai/hypit",
        "license": "unverified",
        "kind": "adapter",
        "available": _HYPIT_AVAILABLE,
        "load_error": _HYPIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hypit_available",
            "hypit_memory_add",
            "hypit_memory_search",
        ],
    }


__all__ = [
    "is_hypit_available",
    "hypit_memory_add",
    "hypit_memory_search",
    "hypit_get_info",
]

if _HYPIT_AVAILABLE:
    _logger.info("hypit adapter configured")
else:
    _logger.debug("hypit adapter not configured")
