"""wiedehopf/tar1090 integration for OKTIMAS.

wiedehopf/tar1090 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wiedehopf/tar1090

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WIEDEHOPF_TAR1090_URL',)
_WIEDEHOPF_TAR1090_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WIEDEHOPF_TAR1090_ENDPOINT = _val
        break
_WIEDEHOPF_TAR1090_AVAILABLE = bool(_WIEDEHOPF_TAR1090_ENDPOINT)
_WIEDEHOPF_TAR1090_IMPORT_ERROR = None if _WIEDEHOPF_TAR1090_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wiedehopf/tar1090 adapter"
)


_logger = logging.getLogger("oktimas.wiedehopf_tar1090")


def is_wiedehopf_tar1090_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WIEDEHOPF_TAR1090_AVAILABLE


def wiedehopf_tar1090_memory_add(text: str, namespace: str = "wiedehopf_tar1090") -> str:
    """Store a note in the OKTIMAS memory layer under the wiedehopf/tar1090 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wiedehopf_tar1090_memory_search(query: str, namespace: str = "wiedehopf_tar1090", k: int = 3) -> list:
    """Search OKTIMAS memory for wiedehopf/tar1090 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wiedehopf_tar1090_get_info() -> dict:
    """Return wiedehopf/tar1090 integration info for discovery/registry."""
    return {
        "name": "wiedehopf/tar1090",
        "repo": "https://github.com/wiedehopf/tar1090",
        "license": "unverified",
        "kind": "adapter",
        "available": _WIEDEHOPF_TAR1090_AVAILABLE,
        "load_error": _WIEDEHOPF_TAR1090_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wiedehopf_tar1090_available",
            "wiedehopf_tar1090_memory_add",
            "wiedehopf_tar1090_memory_search",
        ],
    }


__all__ = [
    "is_wiedehopf_tar1090_available",
    "wiedehopf_tar1090_memory_add",
    "wiedehopf_tar1090_memory_search",
    "wiedehopf_tar1090_get_info",
]

if _WIEDEHOPF_TAR1090_AVAILABLE:
    _logger.info("wiedehopf/tar1090 adapter configured")
else:
    _logger.debug("wiedehopf/tar1090 adapter not configured")
