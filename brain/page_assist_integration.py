"""Page Assist integration for OKTIMAS.

Page Assist (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/n4ze3m/page-assist

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAGE_ASSIST_URL',)
_PAGE_ASSIST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAGE_ASSIST_ENDPOINT = _val
        break
_PAGE_ASSIST_AVAILABLE = bool(_PAGE_ASSIST_ENDPOINT)
_PAGE_ASSIST_IMPORT_ERROR = None if _PAGE_ASSIST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Page Assist adapter"
)


_logger = logging.getLogger("oktimas.page_assist")


def is_page_assist_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAGE_ASSIST_AVAILABLE


def page_assist_memory_add(text: str, namespace: str = "page_assist") -> str:
    """Store a note in the OKTIMAS memory layer under the Page Assist namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def page_assist_memory_search(query: str, namespace: str = "page_assist", k: int = 3) -> list:
    """Search OKTIMAS memory for Page Assist notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def page_assist_get_info() -> dict:
    """Return Page Assist integration info for discovery/registry."""
    return {
        "name": "Page Assist",
        "repo": "https://github.com/n4ze3m/page-assist",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAGE_ASSIST_AVAILABLE,
        "load_error": _PAGE_ASSIST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_page_assist_available",
            "page_assist_memory_add",
            "page_assist_memory_search",
        ],
    }


__all__ = [
    "is_page_assist_available",
    "page_assist_memory_add",
    "page_assist_memory_search",
    "page_assist_get_info",
]

if _PAGE_ASSIST_AVAILABLE:
    _logger.info("Page Assist adapter configured")
else:
    _logger.debug("Page Assist adapter not configured")
