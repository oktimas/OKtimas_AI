"""Debezium integration for OKTIMAS.

Debezium (Apache-2.0) [B279] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/debezium/debezium

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEBEZIUM_URL',)
_DEBEZIUM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEBEZIUM_ENDPOINT = _val
        break
_DEBEZIUM_AVAILABLE = bool(_DEBEZIUM_ENDPOINT)
_DEBEZIUM_IMPORT_ERROR = None if _DEBEZIUM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Debezium adapter"
)


_logger = logging.getLogger("oktimas.debezium")


def is_debezium_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEBEZIUM_AVAILABLE


def debezium_memory_add(text: str, namespace: str = "debezium") -> str:
    """Store a note in the OKTIMAS memory layer under the Debezium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def debezium_memory_search(query: str, namespace: str = "debezium", k: int = 3) -> list:
    """Search OKTIMAS memory for Debezium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def debezium_get_info() -> dict:
    """Return Debezium integration info for discovery/registry."""
    return {
        "name": "Debezium",
        "repo": "https://github.com/debezium/debezium",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _DEBEZIUM_AVAILABLE,
        "load_error": _DEBEZIUM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_debezium_available",
            "debezium_memory_add",
            "debezium_memory_search",
        ],
    }


__all__ = [
    "is_debezium_available",
    "debezium_memory_add",
    "debezium_memory_search",
    "debezium_get_info",
]

if _DEBEZIUM_AVAILABLE:
    _logger.info("Debezium adapter configured")
else:
    _logger.debug("Debezium adapter not configured")
