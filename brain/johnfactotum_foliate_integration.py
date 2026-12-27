"""johnfactotum/foliate integration for OKTIMAS.

johnfactotum/foliate (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/johnfactotum/foliate

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JOHNFACTOTUM_FOLIATE_URL',)
_JOHNFACTOTUM_FOLIATE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JOHNFACTOTUM_FOLIATE_ENDPOINT = _val
        break
_JOHNFACTOTUM_FOLIATE_AVAILABLE = bool(_JOHNFACTOTUM_FOLIATE_ENDPOINT)
_JOHNFACTOTUM_FOLIATE_IMPORT_ERROR = None if _JOHNFACTOTUM_FOLIATE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the johnfactotum/foliate adapter"
)


_logger = logging.getLogger("oktimas.johnfactotum_foliate")


def is_johnfactotum_foliate_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JOHNFACTOTUM_FOLIATE_AVAILABLE


def johnfactotum_foliate_memory_add(text: str, namespace: str = "johnfactotum_foliate") -> str:
    """Store a note in the OKTIMAS memory layer under the johnfactotum/foliate namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def johnfactotum_foliate_memory_search(query: str, namespace: str = "johnfactotum_foliate", k: int = 3) -> list:
    """Search OKTIMAS memory for johnfactotum/foliate notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def johnfactotum_foliate_get_info() -> dict:
    """Return johnfactotum/foliate integration info for discovery/registry."""
    return {
        "name": "johnfactotum/foliate",
        "repo": "https://github.com/johnfactotum/foliate",
        "license": "unverified",
        "kind": "adapter",
        "available": _JOHNFACTOTUM_FOLIATE_AVAILABLE,
        "load_error": _JOHNFACTOTUM_FOLIATE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_johnfactotum_foliate_available",
            "johnfactotum_foliate_memory_add",
            "johnfactotum_foliate_memory_search",
        ],
    }


__all__ = [
    "is_johnfactotum_foliate_available",
    "johnfactotum_foliate_memory_add",
    "johnfactotum_foliate_memory_search",
    "johnfactotum_foliate_get_info",
]

if _JOHNFACTOTUM_FOLIATE_AVAILABLE:
    _logger.info("johnfactotum/foliate adapter configured")
else:
    _logger.debug("johnfactotum/foliate adapter not configured")
