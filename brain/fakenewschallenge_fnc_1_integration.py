"""FakeNewsChallenge/fnc-1 integration for OKTIMAS.

FakeNewsChallenge/fnc-1 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/FakeNewsChallenge/fnc-1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FAKENEWSCHALLENGE_FNC_1_URL',)
_FAKENEWSCHALLENGE_FNC_1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FAKENEWSCHALLENGE_FNC_1_ENDPOINT = _val
        break
_FAKENEWSCHALLENGE_FNC_1_AVAILABLE = bool(_FAKENEWSCHALLENGE_FNC_1_ENDPOINT)
_FAKENEWSCHALLENGE_FNC_1_IMPORT_ERROR = None if _FAKENEWSCHALLENGE_FNC_1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FakeNewsChallenge/fnc-1 adapter"
)


_logger = logging.getLogger("oktimas.fakenewschallenge_fnc_1")


def is_fakenewschallenge_fnc_1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FAKENEWSCHALLENGE_FNC_1_AVAILABLE


def fakenewschallenge_fnc_1_memory_add(text: str, namespace: str = "fakenewschallenge_fnc_1") -> str:
    """Store a note in the OKTIMAS memory layer under the FakeNewsChallenge/fnc-1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fakenewschallenge_fnc_1_memory_search(query: str, namespace: str = "fakenewschallenge_fnc_1", k: int = 3) -> list:
    """Search OKTIMAS memory for FakeNewsChallenge/fnc-1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fakenewschallenge_fnc_1_get_info() -> dict:
    """Return FakeNewsChallenge/fnc-1 integration info for discovery/registry."""
    return {
        "name": "FakeNewsChallenge/fnc-1",
        "repo": "https://github.com/FakeNewsChallenge/fnc-1",
        "license": "unverified",
        "kind": "adapter",
        "available": _FAKENEWSCHALLENGE_FNC_1_AVAILABLE,
        "load_error": _FAKENEWSCHALLENGE_FNC_1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fakenewschallenge_fnc_1_available",
            "fakenewschallenge_fnc_1_memory_add",
            "fakenewschallenge_fnc_1_memory_search",
        ],
    }


__all__ = [
    "is_fakenewschallenge_fnc_1_available",
    "fakenewschallenge_fnc_1_memory_add",
    "fakenewschallenge_fnc_1_memory_search",
    "fakenewschallenge_fnc_1_get_info",
]

if _FAKENEWSCHALLENGE_FNC_1_AVAILABLE:
    _logger.info("FakeNewsChallenge/fnc-1 adapter configured")
else:
    _logger.debug("FakeNewsChallenge/fnc-1 adapter not configured")
