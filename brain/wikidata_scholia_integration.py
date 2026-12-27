"""wikidata/scholia integration for OKTIMAS.

wikidata/scholia (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wikidata/scholia

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIKIDATA_SCHOLIA_URL',)
_WIKIDATA_SCHOLIA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIKIDATA_SCHOLIA_ENDPOINT = _val
        break
_WIKIDATA_SCHOLIA_AVAILABLE = bool(_WIKIDATA_SCHOLIA_ENDPOINT)
_WIKIDATA_SCHOLIA_IMPORT_ERROR = None if _WIKIDATA_SCHOLIA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wikidata/scholia adapter"
)


_logger = logging.getLogger("oktimas.wikidata_scholia")


def is_wikidata_scholia_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIKIDATA_SCHOLIA_AVAILABLE


def wikidata_scholia_memory_add(text: str, namespace: str = "wikidata_scholia") -> str:
    """Store a note in the OKTIMAS memory layer under the wikidata/scholia namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wikidata_scholia_memory_search(query: str, namespace: str = "wikidata_scholia", k: int = 3) -> list:
    """Search OKTIMAS memory for wikidata/scholia notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wikidata_scholia_get_info() -> dict:
    """Return wikidata/scholia integration info for discovery/registry."""
    return {
        "name": "wikidata/scholia",
        "repo": "https://github.com/wikidata/scholia",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIKIDATA_SCHOLIA_AVAILABLE,
        "load_error": _WIKIDATA_SCHOLIA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wikidata_scholia_available",
            "wikidata_scholia_memory_add",
            "wikidata_scholia_memory_search",
        ],
    }


__all__ = [
    "is_wikidata_scholia_available",
    "wikidata_scholia_memory_add",
    "wikidata_scholia_memory_search",
    "wikidata_scholia_get_info",
]

if _WIKIDATA_SCHOLIA_AVAILABLE:
    _logger.info("wikidata/scholia adapter configured")
else:
    _logger.debug("wikidata/scholia adapter not configured")
