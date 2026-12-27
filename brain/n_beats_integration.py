"""N-BEATS integration for OKTIMAS.

N-BEATS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/servicenow/n-beats

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('N_BEATS_URL',)
_N_BEATS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _N_BEATS_ENDPOINT = _val
        break
_N_BEATS_AVAILABLE = bool(_N_BEATS_ENDPOINT)
_N_BEATS_IMPORT_ERROR = None if _N_BEATS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the N-BEATS adapter"
)


_logger = logging.getLogger("oktimas.n_beats")


def is_n_beats_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _N_BEATS_AVAILABLE


def n_beats_memory_add(text: str, namespace: str = "n_beats") -> str:
    """Store a note in the OKTIMAS memory layer under the N-BEATS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def n_beats_memory_search(query: str, namespace: str = "n_beats", k: int = 3) -> list:
    """Search OKTIMAS memory for N-BEATS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def n_beats_get_info() -> dict:
    """Return N-BEATS integration info for discovery/registry."""
    return {
        "name": "N-BEATS",
        "repo": "https://github.com/servicenow/n-beats",
        "license": "unverified",
        "kind": "adapter",
        "available": _N_BEATS_AVAILABLE,
        "load_error": _N_BEATS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_n_beats_available",
            "n_beats_memory_add",
            "n_beats_memory_search",
        ],
    }


__all__ = [
    "is_n_beats_available",
    "n_beats_memory_add",
    "n_beats_memory_search",
    "n_beats_get_info",
]

if _N_BEATS_AVAILABLE:
    _logger.info("N-BEATS adapter configured")
else:
    _logger.debug("N-BEATS adapter not configured")
