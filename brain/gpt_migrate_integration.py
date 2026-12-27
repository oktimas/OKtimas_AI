"""gpt migrate integration for OKTIMAS.

gpt migrate (MIT) [1] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/joshpxyne/gpt-migrate

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPT_MIGRATE_URL',)
_GPT_MIGRATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_MIGRATE_ENDPOINT = _val
        break
_GPT_MIGRATE_AVAILABLE = bool(_GPT_MIGRATE_ENDPOINT)
_GPT_MIGRATE_IMPORT_ERROR = None if _GPT_MIGRATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gpt migrate adapter"
)


_logger = logging.getLogger("oktimas.gpt_migrate")


def is_gpt_migrate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_MIGRATE_AVAILABLE


def gpt_migrate_memory_add(text: str, namespace: str = "gpt_migrate") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt migrate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_migrate_memory_search(query: str, namespace: str = "gpt_migrate", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt migrate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_migrate_get_info() -> dict:
    """Return gpt migrate integration info for discovery/registry."""
    return {
        "name": "gpt migrate",
        "repo": "https://github.com/joshpxyne/gpt-migrate",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPT_MIGRATE_AVAILABLE,
        "load_error": _GPT_MIGRATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_migrate_available",
            "gpt_migrate_memory_add",
            "gpt_migrate_memory_search",
        ],
    }


__all__ = [
    "is_gpt_migrate_available",
    "gpt_migrate_memory_add",
    "gpt_migrate_memory_search",
    "gpt_migrate_get_info",
]

if _GPT_MIGRATE_AVAILABLE:
    _logger.info("gpt migrate adapter configured")
else:
    _logger.debug("gpt migrate adapter not configured")
