"""Account Abstraction (ERC-4337) integration for OKTIMAS.

Account Abstraction (ERC-4337) (unverified) [506] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/eth-infinitism/account-abstraction

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACCOUNT_ABSTRACTION_ERC_4337_URL',)
_ACCOUNT_ABSTRACTION_ERC_4337_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACCOUNT_ABSTRACTION_ERC_4337_ENDPOINT = _val
        break
_ACCOUNT_ABSTRACTION_ERC_4337_AVAILABLE = bool(_ACCOUNT_ABSTRACTION_ERC_4337_ENDPOINT)
_ACCOUNT_ABSTRACTION_ERC_4337_IMPORT_ERROR = None if _ACCOUNT_ABSTRACTION_ERC_4337_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Account Abstraction (ERC-4337) adapter"
)


_logger = logging.getLogger("oktimas.account_abstraction_erc_4337")


def is_account_abstraction_erc_4337_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACCOUNT_ABSTRACTION_ERC_4337_AVAILABLE


def account_abstraction_erc_4337_memory_add(text: str, namespace: str = "account_abstraction_erc_4337") -> str:
    """Store a note in the OKTIMAS memory layer under the Account Abstraction (ERC-4337) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def account_abstraction_erc_4337_memory_search(query: str, namespace: str = "account_abstraction_erc_4337", k: int = 3) -> list:
    """Search OKTIMAS memory for Account Abstraction (ERC-4337) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def account_abstraction_erc_4337_get_info() -> dict:
    """Return Account Abstraction (ERC-4337) integration info for discovery/registry."""
    return {
        "name": "Account Abstraction (ERC-4337)",
        "repo": "https://github.com/eth-infinitism/account-abstraction",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACCOUNT_ABSTRACTION_ERC_4337_AVAILABLE,
        "load_error": _ACCOUNT_ABSTRACTION_ERC_4337_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_account_abstraction_erc_4337_available",
            "account_abstraction_erc_4337_memory_add",
            "account_abstraction_erc_4337_memory_search",
        ],
    }


__all__ = [
    "is_account_abstraction_erc_4337_available",
    "account_abstraction_erc_4337_memory_add",
    "account_abstraction_erc_4337_memory_search",
    "account_abstraction_erc_4337_get_info",
]

if _ACCOUNT_ABSTRACTION_ERC_4337_AVAILABLE:
    _logger.info("Account Abstraction (ERC-4337) adapter configured")
else:
    _logger.debug("Account Abstraction (ERC-4337) adapter not configured")
