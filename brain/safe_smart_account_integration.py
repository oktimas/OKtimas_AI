"""Safe Smart Account integration for OKTIMAS.

Safe Smart Account (unverified) [505] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/safe-fndn/safe-smart-account

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFE_SMART_ACCOUNT_URL',)
_SAFE_SMART_ACCOUNT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFE_SMART_ACCOUNT_ENDPOINT = _val
        break
_SAFE_SMART_ACCOUNT_AVAILABLE = bool(_SAFE_SMART_ACCOUNT_ENDPOINT)
_SAFE_SMART_ACCOUNT_IMPORT_ERROR = None if _SAFE_SMART_ACCOUNT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Safe Smart Account adapter"
)


_logger = logging.getLogger("oktimas.safe_smart_account")


def is_safe_smart_account_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFE_SMART_ACCOUNT_AVAILABLE


def safe_smart_account_memory_add(text: str, namespace: str = "safe_smart_account") -> str:
    """Store a note in the OKTIMAS memory layer under the Safe Smart Account namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safe_smart_account_memory_search(query: str, namespace: str = "safe_smart_account", k: int = 3) -> list:
    """Search OKTIMAS memory for Safe Smart Account notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safe_smart_account_get_info() -> dict:
    """Return Safe Smart Account integration info for discovery/registry."""
    return {
        "name": "Safe Smart Account",
        "repo": "https://github.com/safe-fndn/safe-smart-account",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFE_SMART_ACCOUNT_AVAILABLE,
        "load_error": _SAFE_SMART_ACCOUNT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safe_smart_account_available",
            "safe_smart_account_memory_add",
            "safe_smart_account_memory_search",
        ],
    }


__all__ = [
    "is_safe_smart_account_available",
    "safe_smart_account_memory_add",
    "safe_smart_account_memory_search",
    "safe_smart_account_get_info",
]

if _SAFE_SMART_ACCOUNT_AVAILABLE:
    _logger.info("Safe Smart Account adapter configured")
else:
    _logger.debug("Safe Smart Account adapter not configured")
