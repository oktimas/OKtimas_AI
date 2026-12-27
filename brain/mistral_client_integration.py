"""Mistral Client Python integration for OKTIMAS.

Mistral Client Python (Apache-2.0) [B105] — optional Python package bridge with OKTIMAS memory.
https://github.com/mistralai/client-python

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MISTRAL_CLIENT_AVAILABLE = False
_MISTRAL_CLIENT_IMPORT_ERROR = None
try:
    import mistralai  # type: ignore
    _MISTRAL_CLIENT_AVAILABLE = True
    _MISTRAL_CLIENT_IMPORT_ERROR = None
except Exception as exc:
    _MISTRAL_CLIENT_AVAILABLE = False
    _MISTRAL_CLIENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mistral_client")
_ENV_REQUIRED = ('MISTRAL_API_KEY',)


def is_mistral_client_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MISTRAL_CLIENT_AVAILABLE


def mistral_client_memory_add(text: str, namespace: str = "mistral_client") -> str:
    """Store a note in the OKTIMAS memory layer under the Mistral Client Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mistral_client_memory_search(query: str, namespace: str = "mistral_client", k: int = 3) -> list:
    """Search OKTIMAS memory for Mistral Client Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mistral_client_get_info() -> dict:
    """Return Mistral Client Python integration info for discovery/registry."""
    info = {
        "name": "Mistral Client Python",
        "repo": "https://github.com/mistralai/client-python",
        "license": "Apache-2.0",
        "package": "mistralai",
        "available": _MISTRAL_CLIENT_AVAILABLE,
        "load_error": _MISTRAL_CLIENT_IMPORT_ERROR,
        "capabilities": [
            "is_mistral_client_available",
            "mistral_client_memory_add",
            "mistral_client_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mistral_client_available",
    "mistral_client_memory_add",
    "mistral_client_memory_search",
    "mistral_client_get_info",
]

if _MISTRAL_CLIENT_AVAILABLE:
    _logger.info("Mistral Client Python integration loaded")
else:
    _logger.debug("Mistral Client Python not available - no-op bridge")
