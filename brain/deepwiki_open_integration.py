"""deepwiki-open integration for OKTIMAS.

deepwiki-open (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AsyncFuncAI/deepwiki-open

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DEEPWIKI_OPEN_URL',)
_DEEPWIKI_OPEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DEEPWIKI_OPEN_ENDPOINT = _val
        break
_DEEPWIKI_OPEN_AVAILABLE = bool(_DEEPWIKI_OPEN_ENDPOINT)
_DEEPWIKI_OPEN_IMPORT_ERROR = None if _DEEPWIKI_OPEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the deepwiki-open adapter"
)


_logger = logging.getLogger("oktimas.deepwiki_open")


def is_deepwiki_open_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DEEPWIKI_OPEN_AVAILABLE


def deepwiki_open_memory_add(text: str, namespace: str = "deepwiki_open") -> str:
    """Store a note in the OKTIMAS memory layer under the deepwiki-open namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def deepwiki_open_memory_search(query: str, namespace: str = "deepwiki_open", k: int = 3) -> list:
    """Search OKTIMAS memory for deepwiki-open notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def deepwiki_open_get_info() -> dict:
    """Return deepwiki-open integration info for discovery/registry."""
    return {
        "name": "deepwiki-open",
        "repo": "https://github.com/AsyncFuncAI/deepwiki-open",
        "license": "unverified",
        "kind": "adapter",
        "available": _DEEPWIKI_OPEN_AVAILABLE,
        "load_error": _DEEPWIKI_OPEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_deepwiki_open_available",
            "deepwiki_open_memory_add",
            "deepwiki_open_memory_search",
        ],
    }


__all__ = [
    "is_deepwiki_open_available",
    "deepwiki_open_memory_add",
    "deepwiki_open_memory_search",
    "deepwiki_open_get_info",
]

if _DEEPWIKI_OPEN_AVAILABLE:
    _logger.info("deepwiki-open adapter configured")
else:
    _logger.debug("deepwiki-open adapter not configured")
