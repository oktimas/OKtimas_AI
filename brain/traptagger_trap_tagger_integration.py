"""TrapTagger/trap-tagger integration for OKTIMAS.

TrapTagger/trap-tagger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TrapTagger/trap-tagger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRAPTAGGER_TRAP_TAGGER_URL',)
_TRAPTAGGER_TRAP_TAGGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRAPTAGGER_TRAP_TAGGER_ENDPOINT = _val
        break
_TRAPTAGGER_TRAP_TAGGER_AVAILABLE = bool(_TRAPTAGGER_TRAP_TAGGER_ENDPOINT)
_TRAPTAGGER_TRAP_TAGGER_IMPORT_ERROR = None if _TRAPTAGGER_TRAP_TAGGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TrapTagger/trap-tagger adapter"
)


_logger = logging.getLogger("oktimas.traptagger_trap_tagger")


def is_traptagger_trap_tagger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRAPTAGGER_TRAP_TAGGER_AVAILABLE


def traptagger_trap_tagger_memory_add(text: str, namespace: str = "traptagger_trap_tagger") -> str:
    """Store a note in the OKTIMAS memory layer under the TrapTagger/trap-tagger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def traptagger_trap_tagger_memory_search(query: str, namespace: str = "traptagger_trap_tagger", k: int = 3) -> list:
    """Search OKTIMAS memory for TrapTagger/trap-tagger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def traptagger_trap_tagger_get_info() -> dict:
    """Return TrapTagger/trap-tagger integration info for discovery/registry."""
    return {
        "name": "TrapTagger/trap-tagger",
        "repo": "https://github.com/TrapTagger/trap-tagger",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRAPTAGGER_TRAP_TAGGER_AVAILABLE,
        "load_error": _TRAPTAGGER_TRAP_TAGGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_traptagger_trap_tagger_available",
            "traptagger_trap_tagger_memory_add",
            "traptagger_trap_tagger_memory_search",
        ],
    }


__all__ = [
    "is_traptagger_trap_tagger_available",
    "traptagger_trap_tagger_memory_add",
    "traptagger_trap_tagger_memory_search",
    "traptagger_trap_tagger_get_info",
]

if _TRAPTAGGER_TRAP_TAGGER_AVAILABLE:
    _logger.info("TrapTagger/trap-tagger adapter configured")
else:
    _logger.debug("TrapTagger/trap-tagger adapter not configured")
