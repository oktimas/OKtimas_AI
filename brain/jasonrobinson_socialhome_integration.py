"""jasonrobinson/socialhome integration for OKTIMAS.

jasonrobinson/socialhome (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jasonrobinson/socialhome

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JASONROBINSON_SOCIALHOME_URL',)
_JASONROBINSON_SOCIALHOME_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JASONROBINSON_SOCIALHOME_ENDPOINT = _val
        break
_JASONROBINSON_SOCIALHOME_AVAILABLE = bool(_JASONROBINSON_SOCIALHOME_ENDPOINT)
_JASONROBINSON_SOCIALHOME_IMPORT_ERROR = None if _JASONROBINSON_SOCIALHOME_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jasonrobinson/socialhome adapter"
)


_logger = logging.getLogger("oktimas.jasonrobinson_socialhome")


def is_jasonrobinson_socialhome_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JASONROBINSON_SOCIALHOME_AVAILABLE


def jasonrobinson_socialhome_memory_add(text: str, namespace: str = "jasonrobinson_socialhome") -> str:
    """Store a note in the OKTIMAS memory layer under the jasonrobinson/socialhome namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jasonrobinson_socialhome_memory_search(query: str, namespace: str = "jasonrobinson_socialhome", k: int = 3) -> list:
    """Search OKTIMAS memory for jasonrobinson/socialhome notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jasonrobinson_socialhome_get_info() -> dict:
    """Return jasonrobinson/socialhome integration info for discovery/registry."""
    return {
        "name": "jasonrobinson/socialhome",
        "repo": "https://github.com/jasonrobinson/socialhome",
        "license": "unverified",
        "kind": "adapter",
        "available": _JASONROBINSON_SOCIALHOME_AVAILABLE,
        "load_error": _JASONROBINSON_SOCIALHOME_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jasonrobinson_socialhome_available",
            "jasonrobinson_socialhome_memory_add",
            "jasonrobinson_socialhome_memory_search",
        ],
    }


__all__ = [
    "is_jasonrobinson_socialhome_available",
    "jasonrobinson_socialhome_memory_add",
    "jasonrobinson_socialhome_memory_search",
    "jasonrobinson_socialhome_get_info",
]

if _JASONROBINSON_SOCIALHOME_AVAILABLE:
    _logger.info("jasonrobinson/socialhome adapter configured")
else:
    _logger.debug("jasonrobinson/socialhome adapter not configured")
