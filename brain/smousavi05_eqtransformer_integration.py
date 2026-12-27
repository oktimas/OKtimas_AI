"""smousavi05/EQTransformer integration for OKTIMAS.

smousavi05/EQTransformer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/smousavi05/EQTransformer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SMOUSAVI05_EQTRANSFORMER_URL',)
_SMOUSAVI05_EQTRANSFORMER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SMOUSAVI05_EQTRANSFORMER_ENDPOINT = _val
        break
_SMOUSAVI05_EQTRANSFORMER_AVAILABLE = bool(_SMOUSAVI05_EQTRANSFORMER_ENDPOINT)
_SMOUSAVI05_EQTRANSFORMER_IMPORT_ERROR = None if _SMOUSAVI05_EQTRANSFORMER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the smousavi05/EQTransformer adapter"
)


_logger = logging.getLogger("oktimas.smousavi05_eqtransformer")


def is_smousavi05_eqtransformer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SMOUSAVI05_EQTRANSFORMER_AVAILABLE


def smousavi05_eqtransformer_memory_add(text: str, namespace: str = "smousavi05_eqtransformer") -> str:
    """Store a note in the OKTIMAS memory layer under the smousavi05/EQTransformer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def smousavi05_eqtransformer_memory_search(query: str, namespace: str = "smousavi05_eqtransformer", k: int = 3) -> list:
    """Search OKTIMAS memory for smousavi05/EQTransformer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def smousavi05_eqtransformer_get_info() -> dict:
    """Return smousavi05/EQTransformer integration info for discovery/registry."""
    return {
        "name": "smousavi05/EQTransformer",
        "repo": "https://github.com/smousavi05/EQTransformer",
        "license": "unverified",
        "kind": "adapter",
        "available": _SMOUSAVI05_EQTRANSFORMER_AVAILABLE,
        "load_error": _SMOUSAVI05_EQTRANSFORMER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_smousavi05_eqtransformer_available",
            "smousavi05_eqtransformer_memory_add",
            "smousavi05_eqtransformer_memory_search",
        ],
    }


__all__ = [
    "is_smousavi05_eqtransformer_available",
    "smousavi05_eqtransformer_memory_add",
    "smousavi05_eqtransformer_memory_search",
    "smousavi05_eqtransformer_get_info",
]

if _SMOUSAVI05_EQTRANSFORMER_AVAILABLE:
    _logger.info("smousavi05/EQTransformer adapter configured")
else:
    _logger.debug("smousavi05/EQTransformer adapter not configured")
