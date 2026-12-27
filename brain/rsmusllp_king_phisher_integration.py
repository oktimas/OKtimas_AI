"""rsmusllp/king-phisher integration for OKTIMAS.

rsmusllp/king-phisher (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rsmusllp/king-phisher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RSMUSLLP_KING_PHISHER_URL',)
_RSMUSLLP_KING_PHISHER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RSMUSLLP_KING_PHISHER_ENDPOINT = _val
        break
_RSMUSLLP_KING_PHISHER_AVAILABLE = bool(_RSMUSLLP_KING_PHISHER_ENDPOINT)
_RSMUSLLP_KING_PHISHER_IMPORT_ERROR = None if _RSMUSLLP_KING_PHISHER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the rsmusllp/king-phisher adapter"
)


_logger = logging.getLogger("oktimas.rsmusllp_king_phisher")


def is_rsmusllp_king_phisher_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RSMUSLLP_KING_PHISHER_AVAILABLE


def rsmusllp_king_phisher_memory_add(text: str, namespace: str = "rsmusllp_king_phisher") -> str:
    """Store a note in the OKTIMAS memory layer under the rsmusllp/king-phisher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rsmusllp_king_phisher_memory_search(query: str, namespace: str = "rsmusllp_king_phisher", k: int = 3) -> list:
    """Search OKTIMAS memory for rsmusllp/king-phisher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rsmusllp_king_phisher_get_info() -> dict:
    """Return rsmusllp/king-phisher integration info for discovery/registry."""
    return {
        "name": "rsmusllp/king-phisher",
        "repo": "https://github.com/rsmusllp/king-phisher",
        "license": "unverified",
        "kind": "adapter",
        "available": _RSMUSLLP_KING_PHISHER_AVAILABLE,
        "load_error": _RSMUSLLP_KING_PHISHER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rsmusllp_king_phisher_available",
            "rsmusllp_king_phisher_memory_add",
            "rsmusllp_king_phisher_memory_search",
        ],
    }


__all__ = [
    "is_rsmusllp_king_phisher_available",
    "rsmusllp_king_phisher_memory_add",
    "rsmusllp_king_phisher_memory_search",
    "rsmusllp_king_phisher_get_info",
]

if _RSMUSLLP_KING_PHISHER_AVAILABLE:
    _logger.info("rsmusllp/king-phisher adapter configured")
else:
    _logger.debug("rsmusllp/king-phisher adapter not configured")
