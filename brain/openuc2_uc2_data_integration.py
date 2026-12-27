"""openUC2/UC2-data integration for OKTIMAS.

openUC2/UC2-data (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openUC2/UC2-data

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENUC2_UC2_DATA_URL',)
_OPENUC2_UC2_DATA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENUC2_UC2_DATA_ENDPOINT = _val
        break
_OPENUC2_UC2_DATA_AVAILABLE = bool(_OPENUC2_UC2_DATA_ENDPOINT)
_OPENUC2_UC2_DATA_IMPORT_ERROR = None if _OPENUC2_UC2_DATA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openUC2/UC2-data adapter"
)


_logger = logging.getLogger("oktimas.openuc2_uc2_data")


def is_openuc2_uc2_data_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENUC2_UC2_DATA_AVAILABLE


def openuc2_uc2_data_memory_add(text: str, namespace: str = "openuc2_uc2_data") -> str:
    """Store a note in the OKTIMAS memory layer under the openUC2/UC2-data namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openuc2_uc2_data_memory_search(query: str, namespace: str = "openuc2_uc2_data", k: int = 3) -> list:
    """Search OKTIMAS memory for openUC2/UC2-data notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openuc2_uc2_data_get_info() -> dict:
    """Return openUC2/UC2-data integration info for discovery/registry."""
    return {
        "name": "openUC2/UC2-data",
        "repo": "https://github.com/openUC2/UC2-data",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENUC2_UC2_DATA_AVAILABLE,
        "load_error": _OPENUC2_UC2_DATA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openuc2_uc2_data_available",
            "openuc2_uc2_data_memory_add",
            "openuc2_uc2_data_memory_search",
        ],
    }


__all__ = [
    "is_openuc2_uc2_data_available",
    "openuc2_uc2_data_memory_add",
    "openuc2_uc2_data_memory_search",
    "openuc2_uc2_data_get_info",
]

if _OPENUC2_UC2_DATA_AVAILABLE:
    _logger.info("openUC2/UC2-data adapter configured")
else:
    _logger.debug("openUC2/UC2-data adapter not configured")
