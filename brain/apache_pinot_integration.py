"""Apache Pinot integration for OKTIMAS.

Apache Pinot (unverified) [448] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/pinot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APACHE_PINOT_URL',)
_APACHE_PINOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APACHE_PINOT_ENDPOINT = _val
        break
_APACHE_PINOT_AVAILABLE = bool(_APACHE_PINOT_ENDPOINT)
_APACHE_PINOT_IMPORT_ERROR = None if _APACHE_PINOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Pinot adapter"
)


_logger = logging.getLogger("oktimas.apache_pinot")


def is_apache_pinot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APACHE_PINOT_AVAILABLE


def apache_pinot_memory_add(text: str, namespace: str = "apache_pinot") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Pinot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apache_pinot_memory_search(query: str, namespace: str = "apache_pinot", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Pinot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apache_pinot_get_info() -> dict:
    """Return Apache Pinot integration info for discovery/registry."""
    return {
        "name": "Apache Pinot",
        "repo": "https://github.com/apache/pinot",
        "license": "unverified",
        "kind": "adapter",
        "available": _APACHE_PINOT_AVAILABLE,
        "load_error": _APACHE_PINOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apache_pinot_available",
            "apache_pinot_memory_add",
            "apache_pinot_memory_search",
        ],
    }


__all__ = [
    "is_apache_pinot_available",
    "apache_pinot_memory_add",
    "apache_pinot_memory_search",
    "apache_pinot_get_info",
]

if _APACHE_PINOT_AVAILABLE:
    _logger.info("Apache Pinot adapter configured")
else:
    _logger.debug("Apache Pinot adapter not configured")
