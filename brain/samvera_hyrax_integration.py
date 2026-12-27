"""samvera/hyrax integration for OKTIMAS.

samvera/hyrax (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/samvera/hyrax

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAMVERA_HYRAX_URL',)
_SAMVERA_HYRAX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAMVERA_HYRAX_ENDPOINT = _val
        break
_SAMVERA_HYRAX_AVAILABLE = bool(_SAMVERA_HYRAX_ENDPOINT)
_SAMVERA_HYRAX_IMPORT_ERROR = None if _SAMVERA_HYRAX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the samvera/hyrax adapter"
)


_logger = logging.getLogger("oktimas.samvera_hyrax")


def is_samvera_hyrax_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAMVERA_HYRAX_AVAILABLE


def samvera_hyrax_memory_add(text: str, namespace: str = "samvera_hyrax") -> str:
    """Store a note in the OKTIMAS memory layer under the samvera/hyrax namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def samvera_hyrax_memory_search(query: str, namespace: str = "samvera_hyrax", k: int = 3) -> list:
    """Search OKTIMAS memory for samvera/hyrax notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def samvera_hyrax_get_info() -> dict:
    """Return samvera/hyrax integration info for discovery/registry."""
    return {
        "name": "samvera/hyrax",
        "repo": "https://github.com/samvera/hyrax",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAMVERA_HYRAX_AVAILABLE,
        "load_error": _SAMVERA_HYRAX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_samvera_hyrax_available",
            "samvera_hyrax_memory_add",
            "samvera_hyrax_memory_search",
        ],
    }


__all__ = [
    "is_samvera_hyrax_available",
    "samvera_hyrax_memory_add",
    "samvera_hyrax_memory_search",
    "samvera_hyrax_get_info",
]

if _SAMVERA_HYRAX_AVAILABLE:
    _logger.info("samvera/hyrax adapter configured")
else:
    _logger.debug("samvera/hyrax adapter not configured")
