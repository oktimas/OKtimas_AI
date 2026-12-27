"""fhir-py integration for OKTIMAS.

fhir-py (unverified) [954] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/beda-software/fhir-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FHIR_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FHIR_PY_ENDPOINT = _val
        break
_FHIR_PY_AVAILABLE = bool(_FHIR_PY_ENDPOINT)
_FHIR_PY_IMPORT_ERROR = None if _FHIR_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fhir-py adapter"
)


_logger = logging.getLogger("oktimas.fhir_py")


def is_fhir_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FHIR_PY_AVAILABLE


def fhir_py_memory_add(text: str, namespace: str = "fhir_py") -> str:
    """Store a note in the OKTIMAS memory layer under the fhir-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fhir_py_memory_search(query: str, namespace: str = "fhir_py", k: int = 3) -> list:
    """Search OKTIMAS memory for fhir-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fhir_py_get_info() -> dict:
    """Return fhir-py integration info for discovery/registry."""
    return {
        "name": "fhir-py",
        "repo": "https://github.com/beda-software/fhir-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _FHIR_PY_AVAILABLE,
        "load_error": _FHIR_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fhir_py_available",
            "fhir_py_memory_add",
            "fhir_py_memory_search",
        ],
    }


__all__ = [
    "is_fhir_py_available",
    "fhir_py_memory_add",
    "fhir_py_memory_search",
    "fhir_py_get_info",
]

if _FHIR_PY_AVAILABLE:
    _logger.info("fhir-py adapter configured")
else:
    _logger.debug("fhir-py adapter not configured")
