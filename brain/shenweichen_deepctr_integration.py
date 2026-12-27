"""shenweichen/DeepCTR integration for OKTIMAS.

shenweichen/DeepCTR (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shenweichen/DeepCTR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SHENWEICHEN_DEEPCTR_URL',)
_SHENWEICHEN_DEEPCTR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SHENWEICHEN_DEEPCTR_ENDPOINT = _val
        break
_SHENWEICHEN_DEEPCTR_AVAILABLE = bool(_SHENWEICHEN_DEEPCTR_ENDPOINT)
_SHENWEICHEN_DEEPCTR_IMPORT_ERROR = None if _SHENWEICHEN_DEEPCTR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the shenweichen/DeepCTR adapter"
)


_logger = logging.getLogger("oktimas.shenweichen_deepctr")


def is_shenweichen_deepctr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SHENWEICHEN_DEEPCTR_AVAILABLE


def shenweichen_deepctr_memory_add(text: str, namespace: str = "shenweichen_deepctr") -> str:
    """Store a note in the OKTIMAS memory layer under the shenweichen/DeepCTR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def shenweichen_deepctr_memory_search(query: str, namespace: str = "shenweichen_deepctr", k: int = 3) -> list:
    """Search OKTIMAS memory for shenweichen/DeepCTR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def shenweichen_deepctr_get_info() -> dict:
    """Return shenweichen/DeepCTR integration info for discovery/registry."""
    return {
        "name": "shenweichen/DeepCTR",
        "repo": "https://github.com/shenweichen/DeepCTR",
        "license": "unverified",
        "kind": "adapter",
        "available": _SHENWEICHEN_DEEPCTR_AVAILABLE,
        "load_error": _SHENWEICHEN_DEEPCTR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_shenweichen_deepctr_available",
            "shenweichen_deepctr_memory_add",
            "shenweichen_deepctr_memory_search",
        ],
    }


__all__ = [
    "is_shenweichen_deepctr_available",
    "shenweichen_deepctr_memory_add",
    "shenweichen_deepctr_memory_search",
    "shenweichen_deepctr_get_info",
]

if _SHENWEICHEN_DEEPCTR_AVAILABLE:
    _logger.info("shenweichen/DeepCTR adapter configured")
else:
    _logger.debug("shenweichen/DeepCTR adapter not configured")
