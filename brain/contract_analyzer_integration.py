"""contract-analyzer integration for OKTIMAS.

contract-analyzer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ahmetkumass/contract-analyzer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CONTRACT_ANALYZER_URL',)
_CONTRACT_ANALYZER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CONTRACT_ANALYZER_ENDPOINT = _val
        break
_CONTRACT_ANALYZER_AVAILABLE = bool(_CONTRACT_ANALYZER_ENDPOINT)
_CONTRACT_ANALYZER_IMPORT_ERROR = None if _CONTRACT_ANALYZER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the contract-analyzer adapter"
)


_logger = logging.getLogger("oktimas.contract_analyzer")


def is_contract_analyzer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CONTRACT_ANALYZER_AVAILABLE


def contract_analyzer_memory_add(text: str, namespace: str = "contract_analyzer") -> str:
    """Store a note in the OKTIMAS memory layer under the contract-analyzer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def contract_analyzer_memory_search(query: str, namespace: str = "contract_analyzer", k: int = 3) -> list:
    """Search OKTIMAS memory for contract-analyzer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def contract_analyzer_get_info() -> dict:
    """Return contract-analyzer integration info for discovery/registry."""
    return {
        "name": "contract-analyzer",
        "repo": "https://github.com/ahmetkumass/contract-analyzer",
        "license": "unverified",
        "kind": "adapter",
        "available": _CONTRACT_ANALYZER_AVAILABLE,
        "load_error": _CONTRACT_ANALYZER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_contract_analyzer_available",
            "contract_analyzer_memory_add",
            "contract_analyzer_memory_search",
        ],
    }


__all__ = [
    "is_contract_analyzer_available",
    "contract_analyzer_memory_add",
    "contract_analyzer_memory_search",
    "contract_analyzer_get_info",
]

if _CONTRACT_ANALYZER_AVAILABLE:
    _logger.info("contract-analyzer adapter configured")
else:
    _logger.debug("contract-analyzer adapter not configured")
