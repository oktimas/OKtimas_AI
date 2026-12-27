"""commoncrawl/cc-index-table integration for OKTIMAS.

commoncrawl/cc-index-table (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/commoncrawl/cc-index-table

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMMONCRAWL_CC_INDEX_TABLE_URL',)
_COMMONCRAWL_CC_INDEX_TABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMMONCRAWL_CC_INDEX_TABLE_ENDPOINT = _val
        break
_COMMONCRAWL_CC_INDEX_TABLE_AVAILABLE = bool(_COMMONCRAWL_CC_INDEX_TABLE_ENDPOINT)
_COMMONCRAWL_CC_INDEX_TABLE_IMPORT_ERROR = None if _COMMONCRAWL_CC_INDEX_TABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the commoncrawl/cc-index-table adapter"
)


_logger = logging.getLogger("oktimas.commoncrawl_cc_index_table")


def is_commoncrawl_cc_index_table_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMMONCRAWL_CC_INDEX_TABLE_AVAILABLE


def commoncrawl_cc_index_table_memory_add(text: str, namespace: str = "commoncrawl_cc_index_table") -> str:
    """Store a note in the OKTIMAS memory layer under the commoncrawl/cc-index-table namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def commoncrawl_cc_index_table_memory_search(query: str, namespace: str = "commoncrawl_cc_index_table", k: int = 3) -> list:
    """Search OKTIMAS memory for commoncrawl/cc-index-table notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def commoncrawl_cc_index_table_get_info() -> dict:
    """Return commoncrawl/cc-index-table integration info for discovery/registry."""
    return {
        "name": "commoncrawl/cc-index-table",
        "repo": "https://github.com/commoncrawl/cc-index-table",
        "license": "unverified",
        "kind": "adapter",
        "available": _COMMONCRAWL_CC_INDEX_TABLE_AVAILABLE,
        "load_error": _COMMONCRAWL_CC_INDEX_TABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_commoncrawl_cc_index_table_available",
            "commoncrawl_cc_index_table_memory_add",
            "commoncrawl_cc_index_table_memory_search",
        ],
    }


__all__ = [
    "is_commoncrawl_cc_index_table_available",
    "commoncrawl_cc_index_table_memory_add",
    "commoncrawl_cc_index_table_memory_search",
    "commoncrawl_cc_index_table_get_info",
]

if _COMMONCRAWL_CC_INDEX_TABLE_AVAILABLE:
    _logger.info("commoncrawl/cc-index-table adapter configured")
else:
    _logger.debug("commoncrawl/cc-index-table adapter not configured")
