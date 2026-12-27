"""ACA-Py integration for OKTIMAS.

ACA-Py (unverified) [252] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openwallet-foundation/acapy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACA_PY_URL',)
_ACA_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACA_PY_ENDPOINT = _val
        break
_ACA_PY_AVAILABLE = bool(_ACA_PY_ENDPOINT)
_ACA_PY_IMPORT_ERROR = None if _ACA_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ACA-Py adapter"
)


_logger = logging.getLogger("oktimas.aca_py")


def is_aca_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACA_PY_AVAILABLE


def aca_py_memory_add(text: str, namespace: str = "aca_py") -> str:
    """Store a note in the OKTIMAS memory layer under the ACA-Py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aca_py_memory_search(query: str, namespace: str = "aca_py", k: int = 3) -> list:
    """Search OKTIMAS memory for ACA-Py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aca_py_get_info() -> dict:
    """Return ACA-Py integration info for discovery/registry."""
    return {
        "name": "ACA-Py",
        "repo": "https://github.com/openwallet-foundation/acapy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ACA_PY_AVAILABLE,
        "load_error": _ACA_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aca_py_available",
            "aca_py_memory_add",
            "aca_py_memory_search",
        ],
    }


__all__ = [
    "is_aca_py_available",
    "aca_py_memory_add",
    "aca_py_memory_search",
    "aca_py_get_info",
]

if _ACA_PY_AVAILABLE:
    _logger.info("ACA-Py adapter configured")
else:
    _logger.debug("ACA-Py adapter not configured")
