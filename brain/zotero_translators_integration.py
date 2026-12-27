"""zotero/translators integration for OKTIMAS.

zotero/translators (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zotero/translators

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ZOTERO_TRANSLATORS_URL',)
_ZOTERO_TRANSLATORS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZOTERO_TRANSLATORS_ENDPOINT = _val
        break
_ZOTERO_TRANSLATORS_AVAILABLE = bool(_ZOTERO_TRANSLATORS_ENDPOINT)
_ZOTERO_TRANSLATORS_IMPORT_ERROR = None if _ZOTERO_TRANSLATORS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the zotero/translators adapter"
)


_logger = logging.getLogger("oktimas.zotero_translators")


def is_zotero_translators_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZOTERO_TRANSLATORS_AVAILABLE


def zotero_translators_memory_add(text: str, namespace: str = "zotero_translators") -> str:
    """Store a note in the OKTIMAS memory layer under the zotero/translators namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zotero_translators_memory_search(query: str, namespace: str = "zotero_translators", k: int = 3) -> list:
    """Search OKTIMAS memory for zotero/translators notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zotero_translators_get_info() -> dict:
    """Return zotero/translators integration info for discovery/registry."""
    return {
        "name": "zotero/translators",
        "repo": "https://github.com/zotero/translators",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZOTERO_TRANSLATORS_AVAILABLE,
        "load_error": _ZOTERO_TRANSLATORS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zotero_translators_available",
            "zotero_translators_memory_add",
            "zotero_translators_memory_search",
        ],
    }


__all__ = [
    "is_zotero_translators_available",
    "zotero_translators_memory_add",
    "zotero_translators_memory_search",
    "zotero_translators_get_info",
]

if _ZOTERO_TRANSLATORS_AVAILABLE:
    _logger.info("zotero/translators adapter configured")
else:
    _logger.debug("zotero/translators adapter not configured")
