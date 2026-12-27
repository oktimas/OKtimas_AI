"""unsloth integration for OKTIMAS.

unsloth (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/unslothai/unsloth

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('UNSLOTHAI_UNSLOTH_URL',)
_UNSLOTHAI_UNSLOTH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNSLOTHAI_UNSLOTH_ENDPOINT = _val
        break
_UNSLOTHAI_UNSLOTH_AVAILABLE = bool(_UNSLOTHAI_UNSLOTH_ENDPOINT)
_UNSLOTHAI_UNSLOTH_IMPORT_ERROR = None if _UNSLOTHAI_UNSLOTH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the unsloth adapter"
)


_logger = logging.getLogger("oktimas.unslothai_unsloth")


def is_unslothai_unsloth_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNSLOTHAI_UNSLOTH_AVAILABLE


def unslothai_unsloth_memory_add(text: str, namespace: str = "unslothai_unsloth") -> str:
    """Store a note in the OKTIMAS memory layer under the unsloth namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unslothai_unsloth_memory_search(query: str, namespace: str = "unslothai_unsloth", k: int = 3) -> list:
    """Search OKTIMAS memory for unsloth notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unslothai_unsloth_get_info() -> dict:
    """Return unsloth integration info for discovery/registry."""
    return {
        "name": "unsloth",
        "repo": "https://github.com/unslothai/unsloth",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _UNSLOTHAI_UNSLOTH_AVAILABLE,
        "load_error": _UNSLOTHAI_UNSLOTH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unslothai_unsloth_available",
            "unslothai_unsloth_memory_add",
            "unslothai_unsloth_memory_search",
        ],
    }


__all__ = [
    "is_unslothai_unsloth_available",
    "unslothai_unsloth_memory_add",
    "unslothai_unsloth_memory_search",
    "unslothai_unsloth_get_info",
]

if _UNSLOTHAI_UNSLOTH_AVAILABLE:
    _logger.info("unsloth adapter configured")
else:
    _logger.debug("unsloth adapter not configured")
