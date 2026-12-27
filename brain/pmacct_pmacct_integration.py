"""pmacct/pmacct integration for OKTIMAS.

pmacct/pmacct (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pmacct/pmacct

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PMACCT_PMACCT_URL',)
_PMACCT_PMACCT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PMACCT_PMACCT_ENDPOINT = _val
        break
_PMACCT_PMACCT_AVAILABLE = bool(_PMACCT_PMACCT_ENDPOINT)
_PMACCT_PMACCT_IMPORT_ERROR = None if _PMACCT_PMACCT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pmacct/pmacct adapter"
)


_logger = logging.getLogger("oktimas.pmacct_pmacct")


def is_pmacct_pmacct_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PMACCT_PMACCT_AVAILABLE


def pmacct_pmacct_memory_add(text: str, namespace: str = "pmacct_pmacct") -> str:
    """Store a note in the OKTIMAS memory layer under the pmacct/pmacct namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pmacct_pmacct_memory_search(query: str, namespace: str = "pmacct_pmacct", k: int = 3) -> list:
    """Search OKTIMAS memory for pmacct/pmacct notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pmacct_pmacct_get_info() -> dict:
    """Return pmacct/pmacct integration info for discovery/registry."""
    return {
        "name": "pmacct/pmacct",
        "repo": "https://github.com/pmacct/pmacct",
        "license": "unverified",
        "kind": "adapter",
        "available": _PMACCT_PMACCT_AVAILABLE,
        "load_error": _PMACCT_PMACCT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pmacct_pmacct_available",
            "pmacct_pmacct_memory_add",
            "pmacct_pmacct_memory_search",
        ],
    }


__all__ = [
    "is_pmacct_pmacct_available",
    "pmacct_pmacct_memory_add",
    "pmacct_pmacct_memory_search",
    "pmacct_pmacct_get_info",
]

if _PMACCT_PMACCT_AVAILABLE:
    _logger.info("pmacct/pmacct adapter configured")
else:
    _logger.debug("pmacct/pmacct adapter not configured")
