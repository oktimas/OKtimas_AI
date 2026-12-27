"""Apache Hudi integration for OKTIMAS.

Apache Hudi (Apache-2.0) [B283] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/hudi

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HUDI_DIR',)
_HUDI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HUDI_ENDPOINT = _val
        break
_HUDI_AVAILABLE = bool(_HUDI_ENDPOINT)
_HUDI_IMPORT_ERROR = None if _HUDI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Hudi adapter"
)


_logger = logging.getLogger("oktimas.hudi")


def is_hudi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HUDI_AVAILABLE


def hudi_memory_add(text: str, namespace: str = "hudi") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Hudi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hudi_memory_search(query: str, namespace: str = "hudi", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Hudi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hudi_get_info() -> dict:
    """Return Apache Hudi integration info for discovery/registry."""
    return {
        "name": "Apache Hudi",
        "repo": "https://github.com/apache/hudi",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HUDI_AVAILABLE,
        "load_error": _HUDI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hudi_available",
            "hudi_memory_add",
            "hudi_memory_search",
        ],
    }


__all__ = [
    "is_hudi_available",
    "hudi_memory_add",
    "hudi_memory_search",
    "hudi_get_info",
]

if _HUDI_AVAILABLE:
    _logger.info("Apache Hudi adapter configured")
else:
    _logger.debug("Apache Hudi adapter not configured")
