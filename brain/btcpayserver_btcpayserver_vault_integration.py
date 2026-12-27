"""btcpayserver/btcpayserver-vault integration for OKTIMAS.

btcpayserver/btcpayserver-vault (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/btcpayserver/btcpayserver-vault

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BTCPAYSERVER_BTCPAYSERVER_VAULT_URL',)
_BTCPAYSERVER_BTCPAYSERVER_VAULT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BTCPAYSERVER_BTCPAYSERVER_VAULT_ENDPOINT = _val
        break
_BTCPAYSERVER_BTCPAYSERVER_VAULT_AVAILABLE = bool(_BTCPAYSERVER_BTCPAYSERVER_VAULT_ENDPOINT)
_BTCPAYSERVER_BTCPAYSERVER_VAULT_IMPORT_ERROR = None if _BTCPAYSERVER_BTCPAYSERVER_VAULT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the btcpayserver/btcpayserver-vault adapter"
)


_logger = logging.getLogger("oktimas.btcpayserver_btcpayserver_vault")


def is_btcpayserver_btcpayserver_vault_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BTCPAYSERVER_BTCPAYSERVER_VAULT_AVAILABLE


def btcpayserver_btcpayserver_vault_memory_add(text: str, namespace: str = "btcpayserver_btcpayserver_vault") -> str:
    """Store a note in the OKTIMAS memory layer under the btcpayserver/btcpayserver-vault namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def btcpayserver_btcpayserver_vault_memory_search(query: str, namespace: str = "btcpayserver_btcpayserver_vault", k: int = 3) -> list:
    """Search OKTIMAS memory for btcpayserver/btcpayserver-vault notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def btcpayserver_btcpayserver_vault_get_info() -> dict:
    """Return btcpayserver/btcpayserver-vault integration info for discovery/registry."""
    return {
        "name": "btcpayserver/btcpayserver-vault",
        "repo": "https://github.com/btcpayserver/btcpayserver-vault",
        "license": "unverified",
        "kind": "adapter",
        "available": _BTCPAYSERVER_BTCPAYSERVER_VAULT_AVAILABLE,
        "load_error": _BTCPAYSERVER_BTCPAYSERVER_VAULT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_btcpayserver_btcpayserver_vault_available",
            "btcpayserver_btcpayserver_vault_memory_add",
            "btcpayserver_btcpayserver_vault_memory_search",
        ],
    }


__all__ = [
    "is_btcpayserver_btcpayserver_vault_available",
    "btcpayserver_btcpayserver_vault_memory_add",
    "btcpayserver_btcpayserver_vault_memory_search",
    "btcpayserver_btcpayserver_vault_get_info",
]

if _BTCPAYSERVER_BTCPAYSERVER_VAULT_AVAILABLE:
    _logger.info("btcpayserver/btcpayserver-vault adapter configured")
else:
    _logger.debug("btcpayserver/btcpayserver-vault adapter not configured")
