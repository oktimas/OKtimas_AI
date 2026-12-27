"""ec-jrc/lisflood-code integration for OKTIMAS.

ec-jrc/lisflood-code (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ec-jrc/lisflood-code

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EC_JRC_LISFLOOD_CODE_URL',)
_EC_JRC_LISFLOOD_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EC_JRC_LISFLOOD_CODE_ENDPOINT = _val
        break
_EC_JRC_LISFLOOD_CODE_AVAILABLE = bool(_EC_JRC_LISFLOOD_CODE_ENDPOINT)
_EC_JRC_LISFLOOD_CODE_IMPORT_ERROR = None if _EC_JRC_LISFLOOD_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ec-jrc/lisflood-code adapter"
)


_logger = logging.getLogger("oktimas.ec_jrc_lisflood_code")


def is_ec_jrc_lisflood_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EC_JRC_LISFLOOD_CODE_AVAILABLE


def ec_jrc_lisflood_code_memory_add(text: str, namespace: str = "ec_jrc_lisflood_code") -> str:
    """Store a note in the OKTIMAS memory layer under the ec-jrc/lisflood-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ec_jrc_lisflood_code_memory_search(query: str, namespace: str = "ec_jrc_lisflood_code", k: int = 3) -> list:
    """Search OKTIMAS memory for ec-jrc/lisflood-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ec_jrc_lisflood_code_get_info() -> dict:
    """Return ec-jrc/lisflood-code integration info for discovery/registry."""
    return {
        "name": "ec-jrc/lisflood-code",
        "repo": "https://github.com/ec-jrc/lisflood-code",
        "license": "unverified",
        "kind": "adapter",
        "available": _EC_JRC_LISFLOOD_CODE_AVAILABLE,
        "load_error": _EC_JRC_LISFLOOD_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ec_jrc_lisflood_code_available",
            "ec_jrc_lisflood_code_memory_add",
            "ec_jrc_lisflood_code_memory_search",
        ],
    }


__all__ = [
    "is_ec_jrc_lisflood_code_available",
    "ec_jrc_lisflood_code_memory_add",
    "ec_jrc_lisflood_code_memory_search",
    "ec_jrc_lisflood_code_get_info",
]

if _EC_JRC_LISFLOOD_CODE_AVAILABLE:
    _logger.info("ec-jrc/lisflood-code adapter configured")
else:
    _logger.debug("ec-jrc/lisflood-code adapter not configured")
