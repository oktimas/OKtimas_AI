"""ARM-DOE/pyart integration for OKTIMAS.

ARM-DOE/pyart (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ARM-DOE/pyart

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARM_DOE_PYART_URL',)
_ARM_DOE_PYART_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARM_DOE_PYART_ENDPOINT = _val
        break
_ARM_DOE_PYART_AVAILABLE = bool(_ARM_DOE_PYART_ENDPOINT)
_ARM_DOE_PYART_IMPORT_ERROR = None if _ARM_DOE_PYART_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ARM-DOE/pyart adapter"
)


_logger = logging.getLogger("oktimas.arm_doe_pyart")


def is_arm_doe_pyart_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARM_DOE_PYART_AVAILABLE


def arm_doe_pyart_memory_add(text: str, namespace: str = "arm_doe_pyart") -> str:
    """Store a note in the OKTIMAS memory layer under the ARM-DOE/pyart namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arm_doe_pyart_memory_search(query: str, namespace: str = "arm_doe_pyart", k: int = 3) -> list:
    """Search OKTIMAS memory for ARM-DOE/pyart notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arm_doe_pyart_get_info() -> dict:
    """Return ARM-DOE/pyart integration info for discovery/registry."""
    return {
        "name": "ARM-DOE/pyart",
        "repo": "https://github.com/ARM-DOE/pyart",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARM_DOE_PYART_AVAILABLE,
        "load_error": _ARM_DOE_PYART_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arm_doe_pyart_available",
            "arm_doe_pyart_memory_add",
            "arm_doe_pyart_memory_search",
        ],
    }


__all__ = [
    "is_arm_doe_pyart_available",
    "arm_doe_pyart_memory_add",
    "arm_doe_pyart_memory_search",
    "arm_doe_pyart_get_info",
]

if _ARM_DOE_PYART_AVAILABLE:
    _logger.info("ARM-DOE/pyart adapter configured")
else:
    _logger.debug("ARM-DOE/pyart adapter not configured")
