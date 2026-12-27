"""Table Transformer integration for OKTIMAS.

Table Transformer (unverified) [660] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/table-transformer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TABLE_TRANSFORMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TABLE_TRANSFORMER_ENDPOINT = _val
        break
_TABLE_TRANSFORMER_AVAILABLE = bool(_TABLE_TRANSFORMER_ENDPOINT)
_TABLE_TRANSFORMER_IMPORT_ERROR = None if _TABLE_TRANSFORMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Table Transformer adapter"
)


_logger = logging.getLogger("oktimas.table_transformer")


def is_table_transformer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TABLE_TRANSFORMER_AVAILABLE


def table_transformer_memory_add(text: str, namespace: str = "table_transformer") -> str:
    """Store a note in the OKTIMAS memory layer under the Table Transformer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def table_transformer_memory_search(query: str, namespace: str = "table_transformer", k: int = 3) -> list:
    """Search OKTIMAS memory for Table Transformer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def table_transformer_get_info() -> dict:
    """Return Table Transformer integration info for discovery/registry."""
    return {
        "name": "Table Transformer",
        "repo": "https://github.com/microsoft/table-transformer",
        "license": "unverified",
        "kind": "adapter",
        "available": _TABLE_TRANSFORMER_AVAILABLE,
        "load_error": _TABLE_TRANSFORMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_table_transformer_available",
            "table_transformer_memory_add",
            "table_transformer_memory_search",
        ],
    }


__all__ = [
    "is_table_transformer_available",
    "table_transformer_memory_add",
    "table_transformer_memory_search",
    "table_transformer_get_info",
]

if _TABLE_TRANSFORMER_AVAILABLE:
    _logger.info("Table Transformer adapter configured")
else:
    _logger.debug("Table Transformer adapter not configured")
