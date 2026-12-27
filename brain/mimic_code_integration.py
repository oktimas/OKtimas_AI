"""MIMIC Code integration for OKTIMAS.

MIMIC concepts SQL (data only).
https://github.com/MIT-LCP/mimic-code

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MIMIC_DATA_DIR',)
_MIMIC_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MIMIC_CODE_ENDPOINT = _val
        break
_MIMIC_CODE_AVAILABLE = bool(_MIMIC_CODE_ENDPOINT)
_MIMIC_CODE_IMPORT_ERROR = None if _MIMIC_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MIMIC Code adapter"
)


_logger = logging.getLogger("oktimas.mimic_code")


def is_mimic_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MIMIC_CODE_AVAILABLE


def mimic_code_memory_add(text: str, namespace: str = "mimic_code") -> str:
    """Store a note in the OKTIMAS memory layer under the MIMIC Code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mimic_code_memory_search(query: str, namespace: str = "mimic_code", k: int = 3) -> list:
    """Search OKTIMAS memory for MIMIC Code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mimic_code_get_info() -> dict:
    """Return MIMIC Code integration info for discovery/registry."""
    return {
        "name": "MIMIC Code",
        "repo": "https://github.com/MIT-LCP/mimic-code",
        "license": "MIT",
        "kind": "adapter",
        "available": _MIMIC_CODE_AVAILABLE,
        "load_error": _MIMIC_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mimic_code_available",
            "mimic_code_memory_add",
            "mimic_code_memory_search",
        ],
    }


__all__ = [
    "is_mimic_code_available",
    "mimic_code_memory_add",
    "mimic_code_memory_search",
    "mimic_code_get_info",
]

if _MIMIC_CODE_AVAILABLE:
    _logger.info("MIMIC Code adapter configured")
else:
    _logger.debug("MIMIC Code adapter not configured")
