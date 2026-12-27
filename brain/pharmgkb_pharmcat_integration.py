"""PharmGKB/PharmCAT integration for OKTIMAS.

PharmGKB/PharmCAT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PharmGKB/PharmCAT

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHARMGKB_PHARMCAT_URL',)
_PHARMGKB_PHARMCAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHARMGKB_PHARMCAT_ENDPOINT = _val
        break
_PHARMGKB_PHARMCAT_AVAILABLE = bool(_PHARMGKB_PHARMCAT_ENDPOINT)
_PHARMGKB_PHARMCAT_IMPORT_ERROR = None if _PHARMGKB_PHARMCAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PharmGKB/PharmCAT adapter"
)


_logger = logging.getLogger("oktimas.pharmgkb_pharmcat")


def is_pharmgkb_pharmcat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHARMGKB_PHARMCAT_AVAILABLE


def pharmgkb_pharmcat_memory_add(text: str, namespace: str = "pharmgkb_pharmcat") -> str:
    """Store a note in the OKTIMAS memory layer under the PharmGKB/PharmCAT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pharmgkb_pharmcat_memory_search(query: str, namespace: str = "pharmgkb_pharmcat", k: int = 3) -> list:
    """Search OKTIMAS memory for PharmGKB/PharmCAT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pharmgkb_pharmcat_get_info() -> dict:
    """Return PharmGKB/PharmCAT integration info for discovery/registry."""
    return {
        "name": "PharmGKB/PharmCAT",
        "repo": "https://github.com/PharmGKB/PharmCAT",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHARMGKB_PHARMCAT_AVAILABLE,
        "load_error": _PHARMGKB_PHARMCAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pharmgkb_pharmcat_available",
            "pharmgkb_pharmcat_memory_add",
            "pharmgkb_pharmcat_memory_search",
        ],
    }


__all__ = [
    "is_pharmgkb_pharmcat_available",
    "pharmgkb_pharmcat_memory_add",
    "pharmgkb_pharmcat_memory_search",
    "pharmgkb_pharmcat_get_info",
]

if _PHARMGKB_PHARMCAT_AVAILABLE:
    _logger.info("PharmGKB/PharmCAT adapter configured")
else:
    _logger.debug("PharmGKB/PharmCAT adapter not configured")
