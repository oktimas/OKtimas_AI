"""certificates integration for OKTIMAS.

certificates (license Apache-2.0) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smallstep/certificates

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CERTIFICATES_URL',)
_CERTIFICATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CERTIFICATES_ENDPOINT = _val
        break
_CERTIFICATES_AVAILABLE = bool(_CERTIFICATES_ENDPOINT)
_CERTIFICATES_IMPORT_ERROR = None if _CERTIFICATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the certificates adapter"
)


_logger = logging.getLogger("oktimas.certificates")


def is_certificates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CERTIFICATES_AVAILABLE


def certificates_memory_add(text: str, namespace: str = "certificates") -> str:
    """Store a note in the OKTIMAS memory layer under the certificates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def certificates_memory_search(query: str, namespace: str = "certificates", k: int = 3) -> list:
    """Search OKTIMAS memory for certificates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def certificates_get_info() -> dict:
    """Return certificates integration info for discovery/registry."""
    return {
        "name": "certificates",
        "repo": "https://github.com/smallstep/certificates",
        "license": "unverified",
        "kind": "adapter",
        "available": _CERTIFICATES_AVAILABLE,
        "load_error": _CERTIFICATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_certificates_available",
            "certificates_memory_add",
            "certificates_memory_search",
        ],
    }


__all__ = [
    "is_certificates_available",
    "certificates_memory_add",
    "certificates_memory_search",
    "certificates_get_info",
]

if _CERTIFICATES_AVAILABLE:
    _logger.info("certificates adapter configured")
else:
    _logger.debug("certificates adapter not configured")
