"""SOEM EtherCAT integration for OKTIMAS.

SOEM EtherCAT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openethercatsociety/soem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOEM_ETHERCAT_URL',)
_SOEM_ETHERCAT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOEM_ETHERCAT_ENDPOINT = _val
        break
_SOEM_ETHERCAT_AVAILABLE = bool(_SOEM_ETHERCAT_ENDPOINT)
_SOEM_ETHERCAT_IMPORT_ERROR = None if _SOEM_ETHERCAT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SOEM EtherCAT adapter"
)


_logger = logging.getLogger("oktimas.soem_ethercat")


def is_soem_ethercat_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOEM_ETHERCAT_AVAILABLE


def soem_ethercat_memory_add(text: str, namespace: str = "soem_ethercat") -> str:
    """Store a note in the OKTIMAS memory layer under the SOEM EtherCAT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def soem_ethercat_memory_search(query: str, namespace: str = "soem_ethercat", k: int = 3) -> list:
    """Search OKTIMAS memory for SOEM EtherCAT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def soem_ethercat_get_info() -> dict:
    """Return SOEM EtherCAT integration info for discovery/registry."""
    return {
        "name": "SOEM EtherCAT",
        "repo": "https://github.com/openethercatsociety/soem",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOEM_ETHERCAT_AVAILABLE,
        "load_error": _SOEM_ETHERCAT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_soem_ethercat_available",
            "soem_ethercat_memory_add",
            "soem_ethercat_memory_search",
        ],
    }


__all__ = [
    "is_soem_ethercat_available",
    "soem_ethercat_memory_add",
    "soem_ethercat_memory_search",
    "soem_ethercat_get_info",
]

if _SOEM_ETHERCAT_AVAILABLE:
    _logger.info("SOEM EtherCAT adapter configured")
else:
    _logger.debug("SOEM EtherCAT adapter not configured")
