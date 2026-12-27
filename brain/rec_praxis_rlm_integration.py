"""rec-praxis-rlm integration for OKTIMAS.

rec-praxis-rlm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jmanhype/rec-praxis-rlm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('REC_PRAXIS_RLM_URL',)
_REC_PRAXIS_RLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _REC_PRAXIS_RLM_ENDPOINT = _val
        break
_REC_PRAXIS_RLM_AVAILABLE = bool(_REC_PRAXIS_RLM_ENDPOINT)
_REC_PRAXIS_RLM_IMPORT_ERROR = None if _REC_PRAXIS_RLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rec-praxis-rlm adapter"
)


_logger = logging.getLogger("oktimas.rec_praxis_rlm")


def is_rec_praxis_rlm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _REC_PRAXIS_RLM_AVAILABLE


def rec_praxis_rlm_memory_add(text: str, namespace: str = "rec_praxis_rlm") -> str:
    """Store a note in the OKTIMAS memory layer under the rec-praxis-rlm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rec_praxis_rlm_memory_search(query: str, namespace: str = "rec_praxis_rlm", k: int = 3) -> list:
    """Search OKTIMAS memory for rec-praxis-rlm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rec_praxis_rlm_get_info() -> dict:
    """Return rec-praxis-rlm integration info for discovery/registry."""
    return {
        "name": "rec-praxis-rlm",
        "repo": "https://github.com/jmanhype/rec-praxis-rlm",
        "license": "unverified",
        "kind": "adapter",
        "available": _REC_PRAXIS_RLM_AVAILABLE,
        "load_error": _REC_PRAXIS_RLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rec_praxis_rlm_available",
            "rec_praxis_rlm_memory_add",
            "rec_praxis_rlm_memory_search",
        ],
    }


__all__ = [
    "is_rec_praxis_rlm_available",
    "rec_praxis_rlm_memory_add",
    "rec_praxis_rlm_memory_search",
    "rec_praxis_rlm_get_info",
]

if _REC_PRAXIS_RLM_AVAILABLE:
    _logger.info("rec-praxis-rlm adapter configured")
else:
    _logger.debug("rec-praxis-rlm adapter not configured")
