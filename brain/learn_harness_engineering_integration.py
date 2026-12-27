"""learn-harness-engineering integration for OKTIMAS.

learn-harness-engineering (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/walkinglabs/learn-harness-engineering

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEARN_HARNESS_ENGINEERING_URL',)
_LEARN_HARNESS_ENGINEERING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEARN_HARNESS_ENGINEERING_ENDPOINT = _val
        break
_LEARN_HARNESS_ENGINEERING_AVAILABLE = bool(_LEARN_HARNESS_ENGINEERING_ENDPOINT)
_LEARN_HARNESS_ENGINEERING_IMPORT_ERROR = None if _LEARN_HARNESS_ENGINEERING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the learn-harness-engineering adapter"
)


_logger = logging.getLogger("oktimas.learn_harness_engineering")


def is_learn_harness_engineering_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEARN_HARNESS_ENGINEERING_AVAILABLE


def learn_harness_engineering_memory_add(text: str, namespace: str = "learn_harness_engineering") -> str:
    """Store a note in the OKTIMAS memory layer under the learn-harness-engineering namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def learn_harness_engineering_memory_search(query: str, namespace: str = "learn_harness_engineering", k: int = 3) -> list:
    """Search OKTIMAS memory for learn-harness-engineering notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def learn_harness_engineering_get_info() -> dict:
    """Return learn-harness-engineering integration info for discovery/registry."""
    return {
        "name": "learn-harness-engineering",
        "repo": "https://github.com/walkinglabs/learn-harness-engineering",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEARN_HARNESS_ENGINEERING_AVAILABLE,
        "load_error": _LEARN_HARNESS_ENGINEERING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_learn_harness_engineering_available",
            "learn_harness_engineering_memory_add",
            "learn_harness_engineering_memory_search",
        ],
    }


__all__ = [
    "is_learn_harness_engineering_available",
    "learn_harness_engineering_memory_add",
    "learn_harness_engineering_memory_search",
    "learn_harness_engineering_get_info",
]

if _LEARN_HARNESS_ENGINEERING_AVAILABLE:
    _logger.info("learn-harness-engineering adapter configured")
else:
    _logger.debug("learn-harness-engineering adapter not configured")
