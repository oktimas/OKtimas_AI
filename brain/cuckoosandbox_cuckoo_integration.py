"""cuckoosandbox/cuckoo integration for OKTIMAS.

cuckoosandbox/cuckoo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cuckoosandbox/cuckoo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUCKOOSANDBOX_CUCKOO_URL',)
_CUCKOOSANDBOX_CUCKOO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUCKOOSANDBOX_CUCKOO_ENDPOINT = _val
        break
_CUCKOOSANDBOX_CUCKOO_AVAILABLE = bool(_CUCKOOSANDBOX_CUCKOO_ENDPOINT)
_CUCKOOSANDBOX_CUCKOO_IMPORT_ERROR = None if _CUCKOOSANDBOX_CUCKOO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cuckoosandbox/cuckoo adapter"
)


_logger = logging.getLogger("oktimas.cuckoosandbox_cuckoo")


def is_cuckoosandbox_cuckoo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUCKOOSANDBOX_CUCKOO_AVAILABLE


def cuckoosandbox_cuckoo_memory_add(text: str, namespace: str = "cuckoosandbox_cuckoo") -> str:
    """Store a note in the OKTIMAS memory layer under the cuckoosandbox/cuckoo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cuckoosandbox_cuckoo_memory_search(query: str, namespace: str = "cuckoosandbox_cuckoo", k: int = 3) -> list:
    """Search OKTIMAS memory for cuckoosandbox/cuckoo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cuckoosandbox_cuckoo_get_info() -> dict:
    """Return cuckoosandbox/cuckoo integration info for discovery/registry."""
    return {
        "name": "cuckoosandbox/cuckoo",
        "repo": "https://github.com/cuckoosandbox/cuckoo",
        "license": "unverified",
        "kind": "adapter",
        "available": _CUCKOOSANDBOX_CUCKOO_AVAILABLE,
        "load_error": _CUCKOOSANDBOX_CUCKOO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cuckoosandbox_cuckoo_available",
            "cuckoosandbox_cuckoo_memory_add",
            "cuckoosandbox_cuckoo_memory_search",
        ],
    }


__all__ = [
    "is_cuckoosandbox_cuckoo_available",
    "cuckoosandbox_cuckoo_memory_add",
    "cuckoosandbox_cuckoo_memory_search",
    "cuckoosandbox_cuckoo_get_info",
]

if _CUCKOOSANDBOX_CUCKOO_AVAILABLE:
    _logger.info("cuckoosandbox/cuckoo adapter configured")
else:
    _logger.debug("cuckoosandbox/cuckoo adapter not configured")
