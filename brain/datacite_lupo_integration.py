"""datacite/lupo integration for OKTIMAS.

datacite/lupo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datacite/lupo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DATACITE_LUPO_URL',)
_DATACITE_LUPO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DATACITE_LUPO_ENDPOINT = _val
        break
_DATACITE_LUPO_AVAILABLE = bool(_DATACITE_LUPO_ENDPOINT)
_DATACITE_LUPO_IMPORT_ERROR = None if _DATACITE_LUPO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the datacite/lupo adapter"
)


_logger = logging.getLogger("oktimas.datacite_lupo")


def is_datacite_lupo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DATACITE_LUPO_AVAILABLE


def datacite_lupo_memory_add(text: str, namespace: str = "datacite_lupo") -> str:
    """Store a note in the OKTIMAS memory layer under the datacite/lupo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def datacite_lupo_memory_search(query: str, namespace: str = "datacite_lupo", k: int = 3) -> list:
    """Search OKTIMAS memory for datacite/lupo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def datacite_lupo_get_info() -> dict:
    """Return datacite/lupo integration info for discovery/registry."""
    return {
        "name": "datacite/lupo",
        "repo": "https://github.com/datacite/lupo",
        "license": "unverified",
        "kind": "adapter",
        "available": _DATACITE_LUPO_AVAILABLE,
        "load_error": _DATACITE_LUPO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_datacite_lupo_available",
            "datacite_lupo_memory_add",
            "datacite_lupo_memory_search",
        ],
    }


__all__ = [
    "is_datacite_lupo_available",
    "datacite_lupo_memory_add",
    "datacite_lupo_memory_search",
    "datacite_lupo_get_info",
]

if _DATACITE_LUPO_AVAILABLE:
    _logger.info("datacite/lupo adapter configured")
else:
    _logger.debug("datacite/lupo adapter not configured")
