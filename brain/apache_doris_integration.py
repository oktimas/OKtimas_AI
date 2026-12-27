"""Apache Doris integration for OKTIMAS.

Apache Doris (unverified) [447] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/doris

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APACHE_DORIS_URL',)
_APACHE_DORIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APACHE_DORIS_ENDPOINT = _val
        break
_APACHE_DORIS_AVAILABLE = bool(_APACHE_DORIS_ENDPOINT)
_APACHE_DORIS_IMPORT_ERROR = None if _APACHE_DORIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Doris adapter"
)


_logger = logging.getLogger("oktimas.apache_doris")


def is_apache_doris_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APACHE_DORIS_AVAILABLE


def apache_doris_memory_add(text: str, namespace: str = "apache_doris") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Doris namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apache_doris_memory_search(query: str, namespace: str = "apache_doris", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Doris notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apache_doris_get_info() -> dict:
    """Return Apache Doris integration info for discovery/registry."""
    return {
        "name": "Apache Doris",
        "repo": "https://github.com/apache/doris",
        "license": "unverified",
        "kind": "adapter",
        "available": _APACHE_DORIS_AVAILABLE,
        "load_error": _APACHE_DORIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apache_doris_available",
            "apache_doris_memory_add",
            "apache_doris_memory_search",
        ],
    }


__all__ = [
    "is_apache_doris_available",
    "apache_doris_memory_add",
    "apache_doris_memory_search",
    "apache_doris_get_info",
]

if _APACHE_DORIS_AVAILABLE:
    _logger.info("Apache Doris adapter configured")
else:
    _logger.debug("Apache Doris adapter not configured")
