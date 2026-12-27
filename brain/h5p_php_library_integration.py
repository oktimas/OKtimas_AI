"""h5p-php-library integration for OKTIMAS.

h5p-php-library (unverified) [1404] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/h5p/h5p-php-library

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_H5P_PHP_LIBRARY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _H5P_PHP_LIBRARY_ENDPOINT = _val
        break
_H5P_PHP_LIBRARY_AVAILABLE = bool(_H5P_PHP_LIBRARY_ENDPOINT)
_H5P_PHP_LIBRARY_IMPORT_ERROR = None if _H5P_PHP_LIBRARY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the h5p-php-library adapter"
)


_logger = logging.getLogger("oktimas.h5p_php_library")


def is_h5p_php_library_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _H5P_PHP_LIBRARY_AVAILABLE


def h5p_php_library_memory_add(text: str, namespace: str = "h5p_php_library") -> str:
    """Store a note in the OKTIMAS memory layer under the h5p-php-library namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def h5p_php_library_memory_search(query: str, namespace: str = "h5p_php_library", k: int = 3) -> list:
    """Search OKTIMAS memory for h5p-php-library notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def h5p_php_library_get_info() -> dict:
    """Return h5p-php-library integration info for discovery/registry."""
    return {
        "name": "h5p-php-library",
        "repo": "https://github.com/h5p/h5p-php-library",
        "license": "unverified",
        "kind": "adapter",
        "available": _H5P_PHP_LIBRARY_AVAILABLE,
        "load_error": _H5P_PHP_LIBRARY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_h5p_php_library_available",
            "h5p_php_library_memory_add",
            "h5p_php_library_memory_search",
        ],
    }


__all__ = [
    "is_h5p_php_library_available",
    "h5p_php_library_memory_add",
    "h5p_php_library_memory_search",
    "h5p_php_library_get_info",
]

if _H5P_PHP_LIBRARY_AVAILABLE:
    _logger.info("h5p-php-library adapter configured")
else:
    _logger.debug("h5p-php-library adapter not configured")
