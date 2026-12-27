"""bellingcat/auto-archiver integration for OKTIMAS.

bellingcat/auto-archiver (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bellingcat/auto-archiver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BELLINGCAT_AUTO_ARCHIVER_URL',)
_BELLINGCAT_AUTO_ARCHIVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BELLINGCAT_AUTO_ARCHIVER_ENDPOINT = _val
        break
_BELLINGCAT_AUTO_ARCHIVER_AVAILABLE = bool(_BELLINGCAT_AUTO_ARCHIVER_ENDPOINT)
_BELLINGCAT_AUTO_ARCHIVER_IMPORT_ERROR = None if _BELLINGCAT_AUTO_ARCHIVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bellingcat/auto-archiver adapter"
)


_logger = logging.getLogger("oktimas.bellingcat_auto_archiver")


def is_bellingcat_auto_archiver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BELLINGCAT_AUTO_ARCHIVER_AVAILABLE


def bellingcat_auto_archiver_memory_add(text: str, namespace: str = "bellingcat_auto_archiver") -> str:
    """Store a note in the OKTIMAS memory layer under the bellingcat/auto-archiver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bellingcat_auto_archiver_memory_search(query: str, namespace: str = "bellingcat_auto_archiver", k: int = 3) -> list:
    """Search OKTIMAS memory for bellingcat/auto-archiver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bellingcat_auto_archiver_get_info() -> dict:
    """Return bellingcat/auto-archiver integration info for discovery/registry."""
    return {
        "name": "bellingcat/auto-archiver",
        "repo": "https://github.com/bellingcat/auto-archiver",
        "license": "unverified",
        "kind": "adapter",
        "available": _BELLINGCAT_AUTO_ARCHIVER_AVAILABLE,
        "load_error": _BELLINGCAT_AUTO_ARCHIVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bellingcat_auto_archiver_available",
            "bellingcat_auto_archiver_memory_add",
            "bellingcat_auto_archiver_memory_search",
        ],
    }


__all__ = [
    "is_bellingcat_auto_archiver_available",
    "bellingcat_auto_archiver_memory_add",
    "bellingcat_auto_archiver_memory_search",
    "bellingcat_auto_archiver_get_info",
]

if _BELLINGCAT_AUTO_ARCHIVER_AVAILABLE:
    _logger.info("bellingcat/auto-archiver adapter configured")
else:
    _logger.debug("bellingcat/auto-archiver adapter not configured")
