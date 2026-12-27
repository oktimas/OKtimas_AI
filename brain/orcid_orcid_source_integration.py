"""ORCID/ORCID-Source integration for OKTIMAS.

ORCID/ORCID-Source (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/orcid/orcid-source

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ORCID_ORCID_SOURCE_URL',)
_ORCID_ORCID_SOURCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ORCID_ORCID_SOURCE_ENDPOINT = _val
        break
_ORCID_ORCID_SOURCE_AVAILABLE = bool(_ORCID_ORCID_SOURCE_ENDPOINT)
_ORCID_ORCID_SOURCE_IMPORT_ERROR = None if _ORCID_ORCID_SOURCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ORCID/ORCID-Source adapter"
)


_logger = logging.getLogger("oktimas.orcid_orcid_source")


def is_orcid_orcid_source_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ORCID_ORCID_SOURCE_AVAILABLE


def orcid_orcid_source_memory_add(text: str, namespace: str = "orcid_orcid_source") -> str:
    """Store a note in the OKTIMAS memory layer under the ORCID/ORCID-Source namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def orcid_orcid_source_memory_search(query: str, namespace: str = "orcid_orcid_source", k: int = 3) -> list:
    """Search OKTIMAS memory for ORCID/ORCID-Source notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def orcid_orcid_source_get_info() -> dict:
    """Return ORCID/ORCID-Source integration info for discovery/registry."""
    return {
        "name": "ORCID/ORCID-Source",
        "repo": "https://github.com/orcid/orcid-source",
        "license": "unverified",
        "kind": "adapter",
        "available": _ORCID_ORCID_SOURCE_AVAILABLE,
        "load_error": _ORCID_ORCID_SOURCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_orcid_orcid_source_available",
            "orcid_orcid_source_memory_add",
            "orcid_orcid_source_memory_search",
        ],
    }


__all__ = [
    "is_orcid_orcid_source_available",
    "orcid_orcid_source_memory_add",
    "orcid_orcid_source_memory_search",
    "orcid_orcid_source_get_info",
]

if _ORCID_ORCID_SOURCE_AVAILABLE:
    _logger.info("ORCID/ORCID-Source adapter configured")
else:
    _logger.debug("ORCID/ORCID-Source adapter not configured")
