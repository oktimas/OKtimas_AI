"""cert-manager integration for OKTIMAS.

cert-manager (unverified) [424] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cert-manager/cert-manager

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_CERT_MANAGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CERT_MANAGER_ENDPOINT = _val
        break
_CERT_MANAGER_AVAILABLE = bool(_CERT_MANAGER_ENDPOINT)
_CERT_MANAGER_IMPORT_ERROR = None if _CERT_MANAGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cert-manager adapter"
)


_logger = logging.getLogger("oktimas.cert_manager")


def is_cert_manager_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CERT_MANAGER_AVAILABLE


def cert_manager_memory_add(text: str, namespace: str = "cert_manager") -> str:
    """Store a note in the OKTIMAS memory layer under the cert-manager namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cert_manager_memory_search(query: str, namespace: str = "cert_manager", k: int = 3) -> list:
    """Search OKTIMAS memory for cert-manager notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cert_manager_get_info() -> dict:
    """Return cert-manager integration info for discovery/registry."""
    return {
        "name": "cert-manager",
        "repo": "https://github.com/cert-manager/cert-manager",
        "license": "unverified",
        "kind": "adapter",
        "available": _CERT_MANAGER_AVAILABLE,
        "load_error": _CERT_MANAGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cert_manager_available",
            "cert_manager_memory_add",
            "cert_manager_memory_search",
        ],
    }


__all__ = [
    "is_cert_manager_available",
    "cert_manager_memory_add",
    "cert_manager_memory_search",
    "cert_manager_get_info",
]

if _CERT_MANAGER_AVAILABLE:
    _logger.info("cert-manager adapter configured")
else:
    _logger.debug("cert-manager adapter not configured")
