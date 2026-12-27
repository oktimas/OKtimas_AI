"""pentacent/keila integration for OKTIMAS.

pentacent/keila (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pentacent/keila

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PENTACENT_KEILA_URL',)
_PENTACENT_KEILA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PENTACENT_KEILA_ENDPOINT = _val
        break
_PENTACENT_KEILA_AVAILABLE = bool(_PENTACENT_KEILA_ENDPOINT)
_PENTACENT_KEILA_IMPORT_ERROR = None if _PENTACENT_KEILA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pentacent/keila adapter"
)


_logger = logging.getLogger("oktimas.pentacent_keila")


def is_pentacent_keila_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PENTACENT_KEILA_AVAILABLE


def pentacent_keila_memory_add(text: str, namespace: str = "pentacent_keila") -> str:
    """Store a note in the OKTIMAS memory layer under the pentacent/keila namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pentacent_keila_memory_search(query: str, namespace: str = "pentacent_keila", k: int = 3) -> list:
    """Search OKTIMAS memory for pentacent/keila notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pentacent_keila_get_info() -> dict:
    """Return pentacent/keila integration info for discovery/registry."""
    return {
        "name": "pentacent/keila",
        "repo": "https://github.com/pentacent/keila",
        "license": "unverified",
        "kind": "adapter",
        "available": _PENTACENT_KEILA_AVAILABLE,
        "load_error": _PENTACENT_KEILA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pentacent_keila_available",
            "pentacent_keila_memory_add",
            "pentacent_keila_memory_search",
        ],
    }


__all__ = [
    "is_pentacent_keila_available",
    "pentacent_keila_memory_add",
    "pentacent_keila_memory_search",
    "pentacent_keila_get_info",
]

if _PENTACENT_KEILA_AVAILABLE:
    _logger.info("pentacent/keila adapter configured")
else:
    _logger.debug("pentacent/keila adapter not configured")
