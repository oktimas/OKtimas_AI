"""open-science integration for OKTIMAS.

open-science (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aipoch/open-science

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SCIENCE_URL',)
_OPEN_SCIENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SCIENCE_ENDPOINT = _val
        break
_OPEN_SCIENCE_AVAILABLE = bool(_OPEN_SCIENCE_ENDPOINT)
_OPEN_SCIENCE_IMPORT_ERROR = None if _OPEN_SCIENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-science adapter"
)


_logger = logging.getLogger("oktimas.open_science")


def is_open_science_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SCIENCE_AVAILABLE


def open_science_memory_add(text: str, namespace: str = "open_science") -> str:
    """Store a note in the OKTIMAS memory layer under the open-science namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_science_memory_search(query: str, namespace: str = "open_science", k: int = 3) -> list:
    """Search OKTIMAS memory for open-science notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_science_get_info() -> dict:
    """Return open-science integration info for discovery/registry."""
    return {
        "name": "open-science",
        "repo": "https://github.com/aipoch/open-science",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SCIENCE_AVAILABLE,
        "load_error": _OPEN_SCIENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_science_available",
            "open_science_memory_add",
            "open_science_memory_search",
        ],
    }


__all__ = [
    "is_open_science_available",
    "open_science_memory_add",
    "open_science_memory_search",
    "open_science_get_info",
]

if _OPEN_SCIENCE_AVAILABLE:
    _logger.info("open-science adapter configured")
else:
    _logger.debug("open-science adapter not configured")
