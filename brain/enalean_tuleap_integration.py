"""Enalean/tuleap integration for OKTIMAS.

Enalean/tuleap (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Enalean/tuleap

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENALEAN_TULEAP_URL',)
_ENALEAN_TULEAP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENALEAN_TULEAP_ENDPOINT = _val
        break
_ENALEAN_TULEAP_AVAILABLE = bool(_ENALEAN_TULEAP_ENDPOINT)
_ENALEAN_TULEAP_IMPORT_ERROR = None if _ENALEAN_TULEAP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Enalean/tuleap adapter"
)


_logger = logging.getLogger("oktimas.enalean_tuleap")


def is_enalean_tuleap_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENALEAN_TULEAP_AVAILABLE


def enalean_tuleap_memory_add(text: str, namespace: str = "enalean_tuleap") -> str:
    """Store a note in the OKTIMAS memory layer under the Enalean/tuleap namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def enalean_tuleap_memory_search(query: str, namespace: str = "enalean_tuleap", k: int = 3) -> list:
    """Search OKTIMAS memory for Enalean/tuleap notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def enalean_tuleap_get_info() -> dict:
    """Return Enalean/tuleap integration info for discovery/registry."""
    return {
        "name": "Enalean/tuleap",
        "repo": "https://github.com/Enalean/tuleap",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENALEAN_TULEAP_AVAILABLE,
        "load_error": _ENALEAN_TULEAP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_enalean_tuleap_available",
            "enalean_tuleap_memory_add",
            "enalean_tuleap_memory_search",
        ],
    }


__all__ = [
    "is_enalean_tuleap_available",
    "enalean_tuleap_memory_add",
    "enalean_tuleap_memory_search",
    "enalean_tuleap_get_info",
]

if _ENALEAN_TULEAP_AVAILABLE:
    _logger.info("Enalean/tuleap adapter configured")
else:
    _logger.debug("Enalean/tuleap adapter not configured")
