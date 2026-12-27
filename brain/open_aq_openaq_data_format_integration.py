"""open-aq/openaq-data-format integration for OKTIMAS.

open-aq/openaq-data-format (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-aq/openaq-data-format

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_AQ_OPENAQ_DATA_FORMAT_URL',)
_OPEN_AQ_OPENAQ_DATA_FORMAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_AQ_OPENAQ_DATA_FORMAT_ENDPOINT = _val
        break
_OPEN_AQ_OPENAQ_DATA_FORMAT_AVAILABLE = bool(_OPEN_AQ_OPENAQ_DATA_FORMAT_ENDPOINT)
_OPEN_AQ_OPENAQ_DATA_FORMAT_IMPORT_ERROR = None if _OPEN_AQ_OPENAQ_DATA_FORMAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-aq/openaq-data-format adapter"
)


_logger = logging.getLogger("oktimas.open_aq_openaq_data_format")


def is_open_aq_openaq_data_format_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_AQ_OPENAQ_DATA_FORMAT_AVAILABLE


def open_aq_openaq_data_format_memory_add(text: str, namespace: str = "open_aq_openaq_data_format") -> str:
    """Store a note in the OKTIMAS memory layer under the open-aq/openaq-data-format namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_aq_openaq_data_format_memory_search(query: str, namespace: str = "open_aq_openaq_data_format", k: int = 3) -> list:
    """Search OKTIMAS memory for open-aq/openaq-data-format notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_aq_openaq_data_format_get_info() -> dict:
    """Return open-aq/openaq-data-format integration info for discovery/registry."""
    return {
        "name": "open-aq/openaq-data-format",
        "repo": "https://github.com/open-aq/openaq-data-format",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_AQ_OPENAQ_DATA_FORMAT_AVAILABLE,
        "load_error": _OPEN_AQ_OPENAQ_DATA_FORMAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_aq_openaq_data_format_available",
            "open_aq_openaq_data_format_memory_add",
            "open_aq_openaq_data_format_memory_search",
        ],
    }


__all__ = [
    "is_open_aq_openaq_data_format_available",
    "open_aq_openaq_data_format_memory_add",
    "open_aq_openaq_data_format_memory_search",
    "open_aq_openaq_data_format_get_info",
]

if _OPEN_AQ_OPENAQ_DATA_FORMAT_AVAILABLE:
    _logger.info("open-aq/openaq-data-format adapter configured")
else:
    _logger.debug("open-aq/openaq-data-format adapter not configured")
