"""machine-learning-for-software-engineers integration for OKTIMAS.

machine-learning-for-software-engineers (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ZuzooVn/machine-learning-for-software-engineers

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_URL',)
_MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_ENDPOINT = _val
        break
_MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_AVAILABLE = bool(_MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_ENDPOINT)
_MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_IMPORT_ERROR = None if _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the machine-learning-for-software-engineers adapter"
)


_logger = logging.getLogger("oktimas.machine_learning_for_software_engineers")


def is_machine_learning_for_software_engineers_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_AVAILABLE


def machine_learning_for_software_engineers_memory_add(text: str, namespace: str = "machine_learning_for_software_engineers") -> str:
    """Store a note in the OKTIMAS memory layer under the machine-learning-for-software-engineers namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def machine_learning_for_software_engineers_memory_search(query: str, namespace: str = "machine_learning_for_software_engineers", k: int = 3) -> list:
    """Search OKTIMAS memory for machine-learning-for-software-engineers notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def machine_learning_for_software_engineers_get_info() -> dict:
    """Return machine-learning-for-software-engineers integration info for discovery/registry."""
    return {
        "name": "machine-learning-for-software-engineers",
        "repo": "https://github.com/ZuzooVn/machine-learning-for-software-engineers",
        "license": "unverified",
        "kind": "adapter",
        "available": _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_AVAILABLE,
        "load_error": _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_machine_learning_for_software_engineers_available",
            "machine_learning_for_software_engineers_memory_add",
            "machine_learning_for_software_engineers_memory_search",
        ],
    }


__all__ = [
    "is_machine_learning_for_software_engineers_available",
    "machine_learning_for_software_engineers_memory_add",
    "machine_learning_for_software_engineers_memory_search",
    "machine_learning_for_software_engineers_get_info",
]

if _MACHINE_LEARNING_FOR_SOFTWARE_ENGINEERS_AVAILABLE:
    _logger.info("machine-learning-for-software-engineers adapter configured")
else:
    _logger.debug("machine-learning-for-software-engineers adapter not configured")
