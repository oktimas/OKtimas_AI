"""Apache Guacamole integration for OKTIMAS.

Apache Guacamole (unverified) [59] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/guacamole-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APACHE_GUACAMOLE_URL',)
_APACHE_GUACAMOLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APACHE_GUACAMOLE_ENDPOINT = _val
        break
_APACHE_GUACAMOLE_AVAILABLE = bool(_APACHE_GUACAMOLE_ENDPOINT)
_APACHE_GUACAMOLE_IMPORT_ERROR = None if _APACHE_GUACAMOLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Apache Guacamole adapter"
)


_logger = logging.getLogger("oktimas.apache_guacamole")


def is_apache_guacamole_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APACHE_GUACAMOLE_AVAILABLE


def apache_guacamole_memory_add(text: str, namespace: str = "apache_guacamole") -> str:
    """Store a note in the OKTIMAS memory layer under the Apache Guacamole namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apache_guacamole_memory_search(query: str, namespace: str = "apache_guacamole", k: int = 3) -> list:
    """Search OKTIMAS memory for Apache Guacamole notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apache_guacamole_get_info() -> dict:
    """Return Apache Guacamole integration info for discovery/registry."""
    return {
        "name": "Apache Guacamole",
        "repo": "https://github.com/apache/guacamole-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _APACHE_GUACAMOLE_AVAILABLE,
        "load_error": _APACHE_GUACAMOLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apache_guacamole_available",
            "apache_guacamole_memory_add",
            "apache_guacamole_memory_search",
        ],
    }


__all__ = [
    "is_apache_guacamole_available",
    "apache_guacamole_memory_add",
    "apache_guacamole_memory_search",
    "apache_guacamole_get_info",
]

if _APACHE_GUACAMOLE_AVAILABLE:
    _logger.info("Apache Guacamole adapter configured")
else:
    _logger.debug("Apache Guacamole adapter not configured")
