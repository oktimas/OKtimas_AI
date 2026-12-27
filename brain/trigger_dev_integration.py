"""Trigger.dev integration for OKTIMAS.

Trigger.dev (unverified) [555] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/triggerdotdev/trigger.dev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TRIGGER_DEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRIGGER_DEV_ENDPOINT = _val
        break
_TRIGGER_DEV_AVAILABLE = bool(_TRIGGER_DEV_ENDPOINT)
_TRIGGER_DEV_IMPORT_ERROR = None if _TRIGGER_DEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Trigger.dev adapter"
)


_logger = logging.getLogger("oktimas.trigger_dev")


def is_trigger_dev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRIGGER_DEV_AVAILABLE


def trigger_dev_memory_add(text: str, namespace: str = "trigger_dev") -> str:
    """Store a note in the OKTIMAS memory layer under the Trigger.dev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trigger_dev_memory_search(query: str, namespace: str = "trigger_dev", k: int = 3) -> list:
    """Search OKTIMAS memory for Trigger.dev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trigger_dev_get_info() -> dict:
    """Return Trigger.dev integration info for discovery/registry."""
    return {
        "name": "Trigger.dev",
        "repo": "https://github.com/triggerdotdev/trigger.dev",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRIGGER_DEV_AVAILABLE,
        "load_error": _TRIGGER_DEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trigger_dev_available",
            "trigger_dev_memory_add",
            "trigger_dev_memory_search",
        ],
    }


__all__ = [
    "is_trigger_dev_available",
    "trigger_dev_memory_add",
    "trigger_dev_memory_search",
    "trigger_dev_get_info",
]

if _TRIGGER_DEV_AVAILABLE:
    _logger.info("Trigger.dev adapter configured")
else:
    _logger.debug("Trigger.dev adapter not configured")
