"""kilocode integration for OKTIMAS.

kilocode (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kilo-org/kilocode

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KILO_ORG_KILOCODE_URL',)
_KILO_ORG_KILOCODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KILO_ORG_KILOCODE_ENDPOINT = _val
        break
_KILO_ORG_KILOCODE_AVAILABLE = bool(_KILO_ORG_KILOCODE_ENDPOINT)
_KILO_ORG_KILOCODE_IMPORT_ERROR = None if _KILO_ORG_KILOCODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kilocode adapter"
)


_logger = logging.getLogger("oktimas.kilo_org_kilocode")


def is_kilo_org_kilocode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KILO_ORG_KILOCODE_AVAILABLE


def kilo_org_kilocode_memory_add(text: str, namespace: str = "kilo_org_kilocode") -> str:
    """Store a note in the OKTIMAS memory layer under the kilocode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kilo_org_kilocode_memory_search(query: str, namespace: str = "kilo_org_kilocode", k: int = 3) -> list:
    """Search OKTIMAS memory for kilocode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kilo_org_kilocode_get_info() -> dict:
    """Return kilocode integration info for discovery/registry."""
    return {
        "name": "kilocode",
        "repo": "https://github.com/kilo-org/kilocode",
        "license": "MIT",
        "kind": "adapter",
        "available": _KILO_ORG_KILOCODE_AVAILABLE,
        "load_error": _KILO_ORG_KILOCODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kilo_org_kilocode_available",
            "kilo_org_kilocode_memory_add",
            "kilo_org_kilocode_memory_search",
        ],
    }


__all__ = [
    "is_kilo_org_kilocode_available",
    "kilo_org_kilocode_memory_add",
    "kilo_org_kilocode_memory_search",
    "kilo_org_kilocode_get_info",
]

if _KILO_ORG_KILOCODE_AVAILABLE:
    _logger.info("kilocode adapter configured")
else:
    _logger.debug("kilocode adapter not configured")
