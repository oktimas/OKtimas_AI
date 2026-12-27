"""Open States Scrapers integration for OKTIMAS.

Open States Scrapers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openstates/openstates-scrapers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_STATES_SCRAPERS_URL',)
_OPEN_STATES_SCRAPERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_STATES_SCRAPERS_ENDPOINT = _val
        break
_OPEN_STATES_SCRAPERS_AVAILABLE = bool(_OPEN_STATES_SCRAPERS_ENDPOINT)
_OPEN_STATES_SCRAPERS_IMPORT_ERROR = None if _OPEN_STATES_SCRAPERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open States Scrapers adapter"
)


_logger = logging.getLogger("oktimas.open_states_scrapers")


def is_open_states_scrapers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_STATES_SCRAPERS_AVAILABLE


def open_states_scrapers_memory_add(text: str, namespace: str = "open_states_scrapers") -> str:
    """Store a note in the OKTIMAS memory layer under the Open States Scrapers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_states_scrapers_memory_search(query: str, namespace: str = "open_states_scrapers", k: int = 3) -> list:
    """Search OKTIMAS memory for Open States Scrapers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_states_scrapers_get_info() -> dict:
    """Return Open States Scrapers integration info for discovery/registry."""
    return {
        "name": "Open States Scrapers",
        "repo": "https://github.com/openstates/openstates-scrapers",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_STATES_SCRAPERS_AVAILABLE,
        "load_error": _OPEN_STATES_SCRAPERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_states_scrapers_available",
            "open_states_scrapers_memory_add",
            "open_states_scrapers_memory_search",
        ],
    }


__all__ = [
    "is_open_states_scrapers_available",
    "open_states_scrapers_memory_add",
    "open_states_scrapers_memory_search",
    "open_states_scrapers_get_info",
]

if _OPEN_STATES_SCRAPERS_AVAILABLE:
    _logger.info("Open States Scrapers adapter configured")
else:
    _logger.debug("Open States Scrapers adapter not configured")
