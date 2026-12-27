"""wiedehopf/readsb integration for OKTIMAS.

wiedehopf/readsb (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wiedehopf/readsb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIEDEHOPF_READSB_URL',)
_WIEDEHOPF_READSB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIEDEHOPF_READSB_ENDPOINT = _val
        break
_WIEDEHOPF_READSB_AVAILABLE = bool(_WIEDEHOPF_READSB_ENDPOINT)
_WIEDEHOPF_READSB_IMPORT_ERROR = None if _WIEDEHOPF_READSB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wiedehopf/readsb adapter"
)


_logger = logging.getLogger("oktimas.wiedehopf_readsb")


def is_wiedehopf_readsb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIEDEHOPF_READSB_AVAILABLE


def wiedehopf_readsb_memory_add(text: str, namespace: str = "wiedehopf_readsb") -> str:
    """Store a note in the OKTIMAS memory layer under the wiedehopf/readsb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wiedehopf_readsb_memory_search(query: str, namespace: str = "wiedehopf_readsb", k: int = 3) -> list:
    """Search OKTIMAS memory for wiedehopf/readsb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wiedehopf_readsb_get_info() -> dict:
    """Return wiedehopf/readsb integration info for discovery/registry."""
    return {
        "name": "wiedehopf/readsb",
        "repo": "https://github.com/wiedehopf/readsb",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIEDEHOPF_READSB_AVAILABLE,
        "load_error": _WIEDEHOPF_READSB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wiedehopf_readsb_available",
            "wiedehopf_readsb_memory_add",
            "wiedehopf_readsb_memory_search",
        ],
    }


__all__ = [
    "is_wiedehopf_readsb_available",
    "wiedehopf_readsb_memory_add",
    "wiedehopf_readsb_memory_search",
    "wiedehopf_readsb_get_info",
]

if _WIEDEHOPF_READSB_AVAILABLE:
    _logger.info("wiedehopf/readsb adapter configured")
else:
    _logger.debug("wiedehopf/readsb adapter not configured")
