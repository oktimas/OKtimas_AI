"""Evidence integration for OKTIMAS.

Evidence (MIT) [B342] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/evidence-dev/evidence

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EVIDENCE_DIR',)
_EVIDENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EVIDENCE_ENDPOINT = _val
        break
_EVIDENCE_AVAILABLE = bool(_EVIDENCE_ENDPOINT)
_EVIDENCE_IMPORT_ERROR = None if _EVIDENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Evidence adapter"
)


_logger = logging.getLogger("oktimas.evidence")


def is_evidence_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EVIDENCE_AVAILABLE


def evidence_memory_add(text: str, namespace: str = "evidence") -> str:
    """Store a note in the OKTIMAS memory layer under the Evidence namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def evidence_memory_search(query: str, namespace: str = "evidence", k: int = 3) -> list:
    """Search OKTIMAS memory for Evidence notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def evidence_get_info() -> dict:
    """Return Evidence integration info for discovery/registry."""
    return {
        "name": "Evidence",
        "repo": "https://github.com/evidence-dev/evidence",
        "license": "MIT",
        "kind": "adapter",
        "available": _EVIDENCE_AVAILABLE,
        "load_error": _EVIDENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_evidence_available",
            "evidence_memory_add",
            "evidence_memory_search",
        ],
    }


__all__ = [
    "is_evidence_available",
    "evidence_memory_add",
    "evidence_memory_search",
    "evidence_get_info",
]

if _EVIDENCE_AVAILABLE:
    _logger.info("Evidence adapter configured")
else:
    _logger.debug("Evidence adapter not configured")
