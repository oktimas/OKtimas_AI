"""symphony integration for OKTIMAS.

symphony (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/symphony

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SYMPHONY_URL',)
_SYMPHONY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYMPHONY_ENDPOINT = _val
        break
_SYMPHONY_AVAILABLE = bool(_SYMPHONY_ENDPOINT)
_SYMPHONY_IMPORT_ERROR = None if _SYMPHONY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the symphony adapter"
)


_logger = logging.getLogger("oktimas.symphony")


def is_symphony_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYMPHONY_AVAILABLE


def symphony_memory_add(text: str, namespace: str = "symphony") -> str:
    """Store a note in the OKTIMAS memory layer under the symphony namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def symphony_memory_search(query: str, namespace: str = "symphony", k: int = 3) -> list:
    """Search OKTIMAS memory for symphony notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def symphony_get_info() -> dict:
    """Return symphony integration info for discovery/registry."""
    return {
        "name": "symphony",
        "repo": "https://github.com/openai/symphony",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYMPHONY_AVAILABLE,
        "load_error": _SYMPHONY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_symphony_available",
            "symphony_memory_add",
            "symphony_memory_search",
        ],
    }


__all__ = [
    "is_symphony_available",
    "symphony_memory_add",
    "symphony_memory_search",
    "symphony_get_info",
]

if _SYMPHONY_AVAILABLE:
    _logger.info("symphony adapter configured")
else:
    _logger.debug("symphony adapter not configured")
