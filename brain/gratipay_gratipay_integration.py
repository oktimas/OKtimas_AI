"""gratipay/gratipay integration for OKTIMAS.

gratipay/gratipay (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gratipay/gratipay

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GRATIPAY_GRATIPAY_URL',)
_GRATIPAY_GRATIPAY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GRATIPAY_GRATIPAY_ENDPOINT = _val
        break
_GRATIPAY_GRATIPAY_AVAILABLE = bool(_GRATIPAY_GRATIPAY_ENDPOINT)
_GRATIPAY_GRATIPAY_IMPORT_ERROR = None if _GRATIPAY_GRATIPAY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gratipay/gratipay adapter"
)


_logger = logging.getLogger("oktimas.gratipay_gratipay")


def is_gratipay_gratipay_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GRATIPAY_GRATIPAY_AVAILABLE


def gratipay_gratipay_memory_add(text: str, namespace: str = "gratipay_gratipay") -> str:
    """Store a note in the OKTIMAS memory layer under the gratipay/gratipay namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gratipay_gratipay_memory_search(query: str, namespace: str = "gratipay_gratipay", k: int = 3) -> list:
    """Search OKTIMAS memory for gratipay/gratipay notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gratipay_gratipay_get_info() -> dict:
    """Return gratipay/gratipay integration info for discovery/registry."""
    return {
        "name": "gratipay/gratipay",
        "repo": "https://github.com/gratipay/gratipay",
        "license": "unverified",
        "kind": "adapter",
        "available": _GRATIPAY_GRATIPAY_AVAILABLE,
        "load_error": _GRATIPAY_GRATIPAY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gratipay_gratipay_available",
            "gratipay_gratipay_memory_add",
            "gratipay_gratipay_memory_search",
        ],
    }


__all__ = [
    "is_gratipay_gratipay_available",
    "gratipay_gratipay_memory_add",
    "gratipay_gratipay_memory_search",
    "gratipay_gratipay_get_info",
]

if _GRATIPAY_GRATIPAY_AVAILABLE:
    _logger.info("gratipay/gratipay adapter configured")
else:
    _logger.debug("gratipay/gratipay adapter not configured")
