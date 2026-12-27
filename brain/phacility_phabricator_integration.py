"""phacility/phabricator integration for OKTIMAS.

phacility/phabricator (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phacility/phabricator

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHACILITY_PHABRICATOR_URL',)
_PHACILITY_PHABRICATOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHACILITY_PHABRICATOR_ENDPOINT = _val
        break
_PHACILITY_PHABRICATOR_AVAILABLE = bool(_PHACILITY_PHABRICATOR_ENDPOINT)
_PHACILITY_PHABRICATOR_IMPORT_ERROR = None if _PHACILITY_PHABRICATOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the phacility/phabricator adapter"
)


_logger = logging.getLogger("oktimas.phacility_phabricator")


def is_phacility_phabricator_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHACILITY_PHABRICATOR_AVAILABLE


def phacility_phabricator_memory_add(text: str, namespace: str = "phacility_phabricator") -> str:
    """Store a note in the OKTIMAS memory layer under the phacility/phabricator namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phacility_phabricator_memory_search(query: str, namespace: str = "phacility_phabricator", k: int = 3) -> list:
    """Search OKTIMAS memory for phacility/phabricator notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phacility_phabricator_get_info() -> dict:
    """Return phacility/phabricator integration info for discovery/registry."""
    return {
        "name": "phacility/phabricator",
        "repo": "https://github.com/phacility/phabricator",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHACILITY_PHABRICATOR_AVAILABLE,
        "load_error": _PHACILITY_PHABRICATOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phacility_phabricator_available",
            "phacility_phabricator_memory_add",
            "phacility_phabricator_memory_search",
        ],
    }


__all__ = [
    "is_phacility_phabricator_available",
    "phacility_phabricator_memory_add",
    "phacility_phabricator_memory_search",
    "phacility_phabricator_get_info",
]

if _PHACILITY_PHABRICATOR_AVAILABLE:
    _logger.info("phacility/phabricator adapter configured")
else:
    _logger.debug("phacility/phabricator adapter not configured")
