"""zeroclaw integration for OKTIMAS.

zeroclaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zeroclaw-labs/zeroclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZEROCLAW_URL',)
_ZEROCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZEROCLAW_ENDPOINT = _val
        break
_ZEROCLAW_AVAILABLE = bool(_ZEROCLAW_ENDPOINT)
_ZEROCLAW_IMPORT_ERROR = None if _ZEROCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zeroclaw adapter"
)


_logger = logging.getLogger("oktimas.zeroclaw")


def is_zeroclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZEROCLAW_AVAILABLE


def zeroclaw_memory_add(text: str, namespace: str = "zeroclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the zeroclaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zeroclaw_memory_search(query: str, namespace: str = "zeroclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for zeroclaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zeroclaw_get_info() -> dict:
    """Return zeroclaw integration info for discovery/registry."""
    return {
        "name": "zeroclaw",
        "repo": "https://github.com/zeroclaw-labs/zeroclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZEROCLAW_AVAILABLE,
        "load_error": _ZEROCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zeroclaw_available",
            "zeroclaw_memory_add",
            "zeroclaw_memory_search",
        ],
    }


__all__ = [
    "is_zeroclaw_available",
    "zeroclaw_memory_add",
    "zeroclaw_memory_search",
    "zeroclaw_get_info",
]

if _ZEROCLAW_AVAILABLE:
    _logger.info("zeroclaw adapter configured")
else:
    _logger.debug("zeroclaw adapter not configured")
