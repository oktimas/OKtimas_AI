"""awesome-harness-engineering integration for OKTIMAS.

awesome-harness-engineering (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/walkinglabs/awesome-harness-engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_HARNESS_ENGINEERING_URL',)
_AWESOME_HARNESS_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_HARNESS_ENGINEERING_ENDPOINT = _val
        break
_AWESOME_HARNESS_ENGINEERING_AVAILABLE = bool(_AWESOME_HARNESS_ENGINEERING_ENDPOINT)
_AWESOME_HARNESS_ENGINEERING_IMPORT_ERROR = None if _AWESOME_HARNESS_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-harness-engineering adapter"
)


_logger = logging.getLogger("oktimas.awesome_harness_engineering")


def is_awesome_harness_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_HARNESS_ENGINEERING_AVAILABLE


def awesome_harness_engineering_memory_add(text: str, namespace: str = "awesome_harness_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-harness-engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_harness_engineering_memory_search(query: str, namespace: str = "awesome_harness_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-harness-engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_harness_engineering_get_info() -> dict:
    """Return awesome-harness-engineering integration info for discovery/registry."""
    return {
        "name": "awesome-harness-engineering",
        "repo": "https://github.com/walkinglabs/awesome-harness-engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_HARNESS_ENGINEERING_AVAILABLE,
        "load_error": _AWESOME_HARNESS_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_harness_engineering_available",
            "awesome_harness_engineering_memory_add",
            "awesome_harness_engineering_memory_search",
        ],
    }


__all__ = [
    "is_awesome_harness_engineering_available",
    "awesome_harness_engineering_memory_add",
    "awesome_harness_engineering_memory_search",
    "awesome_harness_engineering_get_info",
]

if _AWESOME_HARNESS_ENGINEERING_AVAILABLE:
    _logger.info("awesome-harness-engineering adapter configured")
else:
    _logger.debug("awesome-harness-engineering adapter not configured")
