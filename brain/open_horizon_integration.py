"""Open Horizon integration for OKTIMAS.

Open Horizon (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-horizon/anax

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_HORIZON_URL',)
_OPEN_HORIZON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_HORIZON_ENDPOINT = _val
        break
_OPEN_HORIZON_AVAILABLE = bool(_OPEN_HORIZON_ENDPOINT)
_OPEN_HORIZON_IMPORT_ERROR = None if _OPEN_HORIZON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Horizon adapter"
)


_logger = logging.getLogger("oktimas.open_horizon")


def is_open_horizon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_HORIZON_AVAILABLE


def open_horizon_memory_add(text: str, namespace: str = "open_horizon") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Horizon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_horizon_memory_search(query: str, namespace: str = "open_horizon", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Horizon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_horizon_get_info() -> dict:
    """Return Open Horizon integration info for discovery/registry."""
    return {
        "name": "Open Horizon",
        "repo": "https://github.com/open-horizon/anax",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_HORIZON_AVAILABLE,
        "load_error": _OPEN_HORIZON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_horizon_available",
            "open_horizon_memory_add",
            "open_horizon_memory_search",
        ],
    }


__all__ = [
    "is_open_horizon_available",
    "open_horizon_memory_add",
    "open_horizon_memory_search",
    "open_horizon_get_info",
]

if _OPEN_HORIZON_AVAILABLE:
    _logger.info("Open Horizon adapter configured")
else:
    _logger.debug("Open Horizon adapter not configured")
