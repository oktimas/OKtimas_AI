"""Flyte integration for OKTIMAS.

Flyte (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/flyteorg/flyte

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FLYTE_URL',)
_FLYTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FLYTE_ENDPOINT = _val
        break
_FLYTE_AVAILABLE = bool(_FLYTE_ENDPOINT)
_FLYTE_IMPORT_ERROR = None if _FLYTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Flyte adapter"
)


_logger = logging.getLogger("oktimas.flyte")


def is_flyte_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FLYTE_AVAILABLE


def flyte_memory_add(text: str, namespace: str = "flyte") -> str:
    """Store a note in the OKTIMAS memory layer under the Flyte namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def flyte_memory_search(query: str, namespace: str = "flyte", k: int = 3) -> list:
    """Search OKTIMAS memory for Flyte notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def flyte_get_info() -> dict:
    """Return Flyte integration info for discovery/registry."""
    return {
        "name": "Flyte",
        "repo": "https://github.com/flyteorg/flyte",
        "license": "unverified",
        "kind": "adapter",
        "available": _FLYTE_AVAILABLE,
        "load_error": _FLYTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_flyte_available",
            "flyte_memory_add",
            "flyte_memory_search",
        ],
    }


__all__ = [
    "is_flyte_available",
    "flyte_memory_add",
    "flyte_memory_search",
    "flyte_get_info",
]

if _FLYTE_AVAILABLE:
    _logger.info("Flyte adapter configured")
else:
    _logger.debug("Flyte adapter not configured")
