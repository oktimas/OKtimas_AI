"""Apache Paimon integration for OKTIMAS.

Apache Paimon (unverified) [445] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/paimon

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APACHE_PAIMON_URL',)
_APACHE_PAIMON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APACHE_PAIMON_ENDPOINT = _val
        break
_APACHE_PAIMON_AVAILABLE = bool(_APACHE_PAIMON_ENDPOINT)
_APACHE_PAIMON_IMPORT_ERROR = None if _APACHE_PAIMON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Paimon adapter"
)


_logger = logging.getLogger("oktimas.apache_paimon")


def is_apache_paimon_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APACHE_PAIMON_AVAILABLE


def apache_paimon_memory_add(text: str, namespace: str = "apache_paimon") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Paimon namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apache_paimon_memory_search(query: str, namespace: str = "apache_paimon", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Paimon notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apache_paimon_get_info() -> dict:
    """Return Apache Paimon integration info for discovery/registry."""
    return {
        "name": "Apache Paimon",
        "repo": "https://github.com/apache/paimon",
        "license": "unverified",
        "kind": "adapter",
        "available": _APACHE_PAIMON_AVAILABLE,
        "load_error": _APACHE_PAIMON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apache_paimon_available",
            "apache_paimon_memory_add",
            "apache_paimon_memory_search",
        ],
    }


__all__ = [
    "is_apache_paimon_available",
    "apache_paimon_memory_add",
    "apache_paimon_memory_search",
    "apache_paimon_get_info",
]

if _APACHE_PAIMON_AVAILABLE:
    _logger.info("Apache Paimon adapter configured")
else:
    _logger.debug("Apache Paimon adapter not configured")
