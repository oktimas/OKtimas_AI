"""Debezium integration for OKTIMAS.

Debezium (unverified) [1147] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/debezium/debezium

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_DEBEZIUM_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEBEZIUM_2_ENDPOINT = _val
        break
_DEBEZIUM_2_AVAILABLE = bool(_DEBEZIUM_2_ENDPOINT)
_DEBEZIUM_2_IMPORT_ERROR = None if _DEBEZIUM_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Debezium adapter"
)


_logger = logging.getLogger("oktimas.debezium_2")


def is_debezium_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEBEZIUM_2_AVAILABLE


def debezium_2_memory_add(text: str, namespace: str = "debezium_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Debezium namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def debezium_2_memory_search(query: str, namespace: str = "debezium_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Debezium notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def debezium_2_get_info() -> dict:
    """Return Debezium integration info for discovery/registry."""
    return {
        "name": "Debezium",
        "repo": "https://github.com/debezium/debezium",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEBEZIUM_2_AVAILABLE,
        "load_error": _DEBEZIUM_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_debezium_2_available",
            "debezium_2_memory_add",
            "debezium_2_memory_search",
        ],
    }


__all__ = [
    "is_debezium_2_available",
    "debezium_2_memory_add",
    "debezium_2_memory_search",
    "debezium_2_get_info",
]

if _DEBEZIUM_2_AVAILABLE:
    _logger.info("Debezium adapter configured")
else:
    _logger.debug("Debezium adapter not configured")
