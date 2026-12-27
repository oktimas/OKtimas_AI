"""Habitat Lab integration for OKTIMAS.

Embodied AI simulator.
https://github.com/facebookresearch/habitat-lab

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HABITAT_DIR',)
_HABITAT_LAB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HABITAT_LAB_ENDPOINT = _val
        break
_HABITAT_LAB_AVAILABLE = bool(_HABITAT_LAB_ENDPOINT)
_HABITAT_LAB_IMPORT_ERROR = None if _HABITAT_LAB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Habitat Lab adapter"
)


_logger = logging.getLogger("oktimas.habitat_lab")


def is_habitat_lab_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HABITAT_LAB_AVAILABLE


def habitat_lab_memory_add(text: str, namespace: str = "habitat_lab") -> str:
    """Store a note in the OKTIMAS memory layer under the Habitat Lab namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def habitat_lab_memory_search(query: str, namespace: str = "habitat_lab", k: int = 3) -> list:
    """Search OKTIMAS memory for Habitat Lab notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def habitat_lab_get_info() -> dict:
    """Return Habitat Lab integration info for discovery/registry."""
    return {
        "name": "Habitat Lab",
        "repo": "https://github.com/facebookresearch/habitat-lab",
        "license": "MIT",
        "kind": "adapter",
        "available": _HABITAT_LAB_AVAILABLE,
        "load_error": _HABITAT_LAB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_habitat_lab_available",
            "habitat_lab_memory_add",
            "habitat_lab_memory_search",
        ],
    }


__all__ = [
    "is_habitat_lab_available",
    "habitat_lab_memory_add",
    "habitat_lab_memory_search",
    "habitat_lab_get_info",
]

if _HABITAT_LAB_AVAILABLE:
    _logger.info("Habitat Lab adapter configured")
else:
    _logger.debug("Habitat Lab adapter not configured")
