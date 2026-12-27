"""beefproject/beef integration for OKTIMAS.

beefproject/beef (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beefproject/beef

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BEEFPROJECT_BEEF_URL',)
_BEEFPROJECT_BEEF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BEEFPROJECT_BEEF_ENDPOINT = _val
        break
_BEEFPROJECT_BEEF_AVAILABLE = bool(_BEEFPROJECT_BEEF_ENDPOINT)
_BEEFPROJECT_BEEF_IMPORT_ERROR = None if _BEEFPROJECT_BEEF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the beefproject/beef adapter"
)


_logger = logging.getLogger("oktimas.beefproject_beef")


def is_beefproject_beef_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BEEFPROJECT_BEEF_AVAILABLE


def beefproject_beef_memory_add(text: str, namespace: str = "beefproject_beef") -> str:
    """Store a note in the OKTIMAS memory layer under the beefproject/beef namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def beefproject_beef_memory_search(query: str, namespace: str = "beefproject_beef", k: int = 3) -> list:
    """Search OKTIMAS memory for beefproject/beef notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def beefproject_beef_get_info() -> dict:
    """Return beefproject/beef integration info for discovery/registry."""
    return {
        "name": "beefproject/beef",
        "repo": "https://github.com/beefproject/beef",
        "license": "unverified",
        "kind": "adapter",
        "available": _BEEFPROJECT_BEEF_AVAILABLE,
        "load_error": _BEEFPROJECT_BEEF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_beefproject_beef_available",
            "beefproject_beef_memory_add",
            "beefproject_beef_memory_search",
        ],
    }


__all__ = [
    "is_beefproject_beef_available",
    "beefproject_beef_memory_add",
    "beefproject_beef_memory_search",
    "beefproject_beef_get_info",
]

if _BEEFPROJECT_BEEF_AVAILABLE:
    _logger.info("beefproject/beef adapter configured")
else:
    _logger.debug("beefproject/beef adapter not configured")
