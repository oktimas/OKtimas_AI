"""DA-Code integration for OKTIMAS.

DA-Code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yiyihum/da-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DA_CODE_URL',)
_DA_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DA_CODE_ENDPOINT = _val
        break
_DA_CODE_AVAILABLE = bool(_DA_CODE_ENDPOINT)
_DA_CODE_IMPORT_ERROR = None if _DA_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the DA-Code adapter"
)


_logger = logging.getLogger("oktimas.da_code")


def is_da_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DA_CODE_AVAILABLE


def da_code_memory_add(text: str, namespace: str = "da_code") -> str:
    """Store a note in the OKTIMAS memory layer under the DA-Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def da_code_memory_search(query: str, namespace: str = "da_code", k: int = 3) -> list:
    """Search OKTIMAS memory for DA-Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def da_code_get_info() -> dict:
    """Return DA-Code integration info for discovery/registry."""
    return {
        "name": "DA-Code",
        "repo": "https://github.com/yiyihum/da-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _DA_CODE_AVAILABLE,
        "load_error": _DA_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_da_code_available",
            "da_code_memory_add",
            "da_code_memory_search",
        ],
    }


__all__ = [
    "is_da_code_available",
    "da_code_memory_add",
    "da_code_memory_search",
    "da_code_get_info",
]

if _DA_CODE_AVAILABLE:
    _logger.info("DA-Code adapter configured")
else:
    _logger.debug("DA-Code adapter not configured")
