"""Loki integration for OKTIMAS.

Loki (unverified) [392] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grafana/loki

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_LOKI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOKI_ENDPOINT = _val
        break
_LOKI_AVAILABLE = bool(_LOKI_ENDPOINT)
_LOKI_IMPORT_ERROR = None if _LOKI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Loki adapter"
)


_logger = logging.getLogger("oktimas.loki")


def is_loki_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOKI_AVAILABLE


def loki_memory_add(text: str, namespace: str = "loki") -> str:
    """Store a note in the OKTIMAS memory layer under the Loki namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def loki_memory_search(query: str, namespace: str = "loki", k: int = 3) -> list:
    """Search OKTIMAS memory for Loki notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def loki_get_info() -> dict:
    """Return Loki integration info for discovery/registry."""
    return {
        "name": "Loki",
        "repo": "https://github.com/grafana/loki",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOKI_AVAILABLE,
        "load_error": _LOKI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_loki_available",
            "loki_memory_add",
            "loki_memory_search",
        ],
    }


__all__ = [
    "is_loki_available",
    "loki_memory_add",
    "loki_memory_search",
    "loki_get_info",
]

if _LOKI_AVAILABLE:
    _logger.info("Loki adapter configured")
else:
    _logger.debug("Loki adapter not configured")
