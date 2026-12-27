"""OpenMDAO/pyCycle integration for OKTIMAS.

OpenMDAO/pyCycle (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenMDAO/pyCycle

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENMDAO_PYCYCLE_URL',)
_OPENMDAO_PYCYCLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENMDAO_PYCYCLE_ENDPOINT = _val
        break
_OPENMDAO_PYCYCLE_AVAILABLE = bool(_OPENMDAO_PYCYCLE_ENDPOINT)
_OPENMDAO_PYCYCLE_IMPORT_ERROR = None if _OPENMDAO_PYCYCLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenMDAO/pyCycle adapter"
)


_logger = logging.getLogger("oktimas.openmdao_pycycle")


def is_openmdao_pycycle_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENMDAO_PYCYCLE_AVAILABLE


def openmdao_pycycle_memory_add(text: str, namespace: str = "openmdao_pycycle") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenMDAO/pyCycle namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openmdao_pycycle_memory_search(query: str, namespace: str = "openmdao_pycycle", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenMDAO/pyCycle notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openmdao_pycycle_get_info() -> dict:
    """Return OpenMDAO/pyCycle integration info for discovery/registry."""
    return {
        "name": "OpenMDAO/pyCycle",
        "repo": "https://github.com/OpenMDAO/pyCycle",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENMDAO_PYCYCLE_AVAILABLE,
        "load_error": _OPENMDAO_PYCYCLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openmdao_pycycle_available",
            "openmdao_pycycle_memory_add",
            "openmdao_pycycle_memory_search",
        ],
    }


__all__ = [
    "is_openmdao_pycycle_available",
    "openmdao_pycycle_memory_add",
    "openmdao_pycycle_memory_search",
    "openmdao_pycycle_get_info",
]

if _OPENMDAO_PYCYCLE_AVAILABLE:
    _logger.info("OpenMDAO/pyCycle adapter configured")
else:
    _logger.debug("OpenMDAO/pyCycle adapter not configured")
