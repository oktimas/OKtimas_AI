"""BioNeMo Framework integration for OKTIMAS.

BioNeMo Framework (unverified) [1003] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NVIDIA-BioNeMo/bionemo-recipes

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_BIONEMO_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIONEMO_FRAMEWORK_ENDPOINT = _val
        break
_BIONEMO_FRAMEWORK_AVAILABLE = bool(_BIONEMO_FRAMEWORK_ENDPOINT)
_BIONEMO_FRAMEWORK_IMPORT_ERROR = None if _BIONEMO_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BioNeMo Framework adapter"
)


_logger = logging.getLogger("oktimas.bionemo_framework")


def is_bionemo_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIONEMO_FRAMEWORK_AVAILABLE


def bionemo_framework_memory_add(text: str, namespace: str = "bionemo_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the BioNeMo Framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bionemo_framework_memory_search(query: str, namespace: str = "bionemo_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for BioNeMo Framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bionemo_framework_get_info() -> dict:
    """Return BioNeMo Framework integration info for discovery/registry."""
    return {
        "name": "BioNeMo Framework",
        "repo": "https://github.com/NVIDIA-BioNeMo/bionemo-recipes",
        "license": "unverified",
        "kind": "adapter",
        "available": _BIONEMO_FRAMEWORK_AVAILABLE,
        "load_error": _BIONEMO_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bionemo_framework_available",
            "bionemo_framework_memory_add",
            "bionemo_framework_memory_search",
        ],
    }


__all__ = [
    "is_bionemo_framework_available",
    "bionemo_framework_memory_add",
    "bionemo_framework_memory_search",
    "bionemo_framework_get_info",
]

if _BIONEMO_FRAMEWORK_AVAILABLE:
    _logger.info("BioNeMo Framework adapter configured")
else:
    _logger.debug("BioNeMo Framework adapter not configured")
