"""elabftw/elabftw integration for OKTIMAS.

elabftw/elabftw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/elabftw/elabftw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELABFTW_ELABFTW_URL',)
_ELABFTW_ELABFTW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELABFTW_ELABFTW_ENDPOINT = _val
        break
_ELABFTW_ELABFTW_AVAILABLE = bool(_ELABFTW_ELABFTW_ENDPOINT)
_ELABFTW_ELABFTW_IMPORT_ERROR = None if _ELABFTW_ELABFTW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the elabftw/elabftw adapter"
)


_logger = logging.getLogger("oktimas.elabftw_elabftw")


def is_elabftw_elabftw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELABFTW_ELABFTW_AVAILABLE


def elabftw_elabftw_memory_add(text: str, namespace: str = "elabftw_elabftw") -> str:
    """Store a note in the OKTIMAS memory layer under the elabftw/elabftw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def elabftw_elabftw_memory_search(query: str, namespace: str = "elabftw_elabftw", k: int = 3) -> list:
    """Search OKTIMAS memory for elabftw/elabftw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def elabftw_elabftw_get_info() -> dict:
    """Return elabftw/elabftw integration info for discovery/registry."""
    return {
        "name": "elabftw/elabftw",
        "repo": "https://github.com/elabftw/elabftw",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELABFTW_ELABFTW_AVAILABLE,
        "load_error": _ELABFTW_ELABFTW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_elabftw_elabftw_available",
            "elabftw_elabftw_memory_add",
            "elabftw_elabftw_memory_search",
        ],
    }


__all__ = [
    "is_elabftw_elabftw_available",
    "elabftw_elabftw_memory_add",
    "elabftw_elabftw_memory_search",
    "elabftw_elabftw_get_info",
]

if _ELABFTW_ELABFTW_AVAILABLE:
    _logger.info("elabftw/elabftw adapter configured")
else:
    _logger.debug("elabftw/elabftw adapter not configured")
