"""e2nIEE/pandapipes integration for OKTIMAS.

e2nIEE/pandapipes (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e2nIEE/pandapipes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('E2NIEE_PANDAPIPES_URL',)
_E2NIEE_PANDAPIPES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _E2NIEE_PANDAPIPES_ENDPOINT = _val
        break
_E2NIEE_PANDAPIPES_AVAILABLE = bool(_E2NIEE_PANDAPIPES_ENDPOINT)
_E2NIEE_PANDAPIPES_IMPORT_ERROR = None if _E2NIEE_PANDAPIPES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the e2nIEE/pandapipes adapter"
)


_logger = logging.getLogger("oktimas.e2niee_pandapipes")


def is_e2niee_pandapipes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _E2NIEE_PANDAPIPES_AVAILABLE


def e2niee_pandapipes_memory_add(text: str, namespace: str = "e2niee_pandapipes") -> str:
    """Store a note in the OKTIMAS memory layer under the e2nIEE/pandapipes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e2niee_pandapipes_memory_search(query: str, namespace: str = "e2niee_pandapipes", k: int = 3) -> list:
    """Search OKTIMAS memory for e2nIEE/pandapipes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e2niee_pandapipes_get_info() -> dict:
    """Return e2nIEE/pandapipes integration info for discovery/registry."""
    return {
        "name": "e2nIEE/pandapipes",
        "repo": "https://github.com/e2nIEE/pandapipes",
        "license": "unverified",
        "kind": "adapter",
        "available": _E2NIEE_PANDAPIPES_AVAILABLE,
        "load_error": _E2NIEE_PANDAPIPES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_e2niee_pandapipes_available",
            "e2niee_pandapipes_memory_add",
            "e2niee_pandapipes_memory_search",
        ],
    }


__all__ = [
    "is_e2niee_pandapipes_available",
    "e2niee_pandapipes_memory_add",
    "e2niee_pandapipes_memory_search",
    "e2niee_pandapipes_get_info",
]

if _E2NIEE_PANDAPIPES_AVAILABLE:
    _logger.info("e2nIEE/pandapipes adapter configured")
else:
    _logger.debug("e2nIEE/pandapipes adapter not configured")
