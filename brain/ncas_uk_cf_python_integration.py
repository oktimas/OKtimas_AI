"""NCAS-UK/cf-python integration for OKTIMAS.

NCAS-UK/cf-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NCAS-UK/cf-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NCAS_UK_CF_PYTHON_URL',)
_NCAS_UK_CF_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NCAS_UK_CF_PYTHON_ENDPOINT = _val
        break
_NCAS_UK_CF_PYTHON_AVAILABLE = bool(_NCAS_UK_CF_PYTHON_ENDPOINT)
_NCAS_UK_CF_PYTHON_IMPORT_ERROR = None if _NCAS_UK_CF_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NCAS-UK/cf-python adapter"
)


_logger = logging.getLogger("oktimas.ncas_uk_cf_python")


def is_ncas_uk_cf_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NCAS_UK_CF_PYTHON_AVAILABLE


def ncas_uk_cf_python_memory_add(text: str, namespace: str = "ncas_uk_cf_python") -> str:
    """Store a note in the OKTIMAS memory layer under the NCAS-UK/cf-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ncas_uk_cf_python_memory_search(query: str, namespace: str = "ncas_uk_cf_python", k: int = 3) -> list:
    """Search OKTIMAS memory for NCAS-UK/cf-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ncas_uk_cf_python_get_info() -> dict:
    """Return NCAS-UK/cf-python integration info for discovery/registry."""
    return {
        "name": "NCAS-UK/cf-python",
        "repo": "https://github.com/NCAS-UK/cf-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _NCAS_UK_CF_PYTHON_AVAILABLE,
        "load_error": _NCAS_UK_CF_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ncas_uk_cf_python_available",
            "ncas_uk_cf_python_memory_add",
            "ncas_uk_cf_python_memory_search",
        ],
    }


__all__ = [
    "is_ncas_uk_cf_python_available",
    "ncas_uk_cf_python_memory_add",
    "ncas_uk_cf_python_memory_search",
    "ncas_uk_cf_python_get_info",
]

if _NCAS_UK_CF_PYTHON_AVAILABLE:
    _logger.info("NCAS-UK/cf-python adapter configured")
else:
    _logger.debug("NCAS-UK/cf-python adapter not configured")
