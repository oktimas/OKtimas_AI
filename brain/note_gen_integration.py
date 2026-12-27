"""note-gen integration for OKTIMAS.

note-gen (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codexu/note-gen

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOTE_GEN_URL',)
_NOTE_GEN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOTE_GEN_ENDPOINT = _val
        break
_NOTE_GEN_AVAILABLE = bool(_NOTE_GEN_ENDPOINT)
_NOTE_GEN_IMPORT_ERROR = None if _NOTE_GEN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the note-gen adapter"
)


_logger = logging.getLogger("oktimas.note_gen")


def is_note_gen_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOTE_GEN_AVAILABLE


def note_gen_memory_add(text: str, namespace: str = "note_gen") -> str:
    """Store a note in the OKTIMAS memory layer under the note-gen namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def note_gen_memory_search(query: str, namespace: str = "note_gen", k: int = 3) -> list:
    """Search OKTIMAS memory for note-gen notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def note_gen_get_info() -> dict:
    """Return note-gen integration info for discovery/registry."""
    return {
        "name": "note-gen",
        "repo": "https://github.com/codexu/note-gen",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOTE_GEN_AVAILABLE,
        "load_error": _NOTE_GEN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_note_gen_available",
            "note_gen_memory_add",
            "note_gen_memory_search",
        ],
    }


__all__ = [
    "is_note_gen_available",
    "note_gen_memory_add",
    "note_gen_memory_search",
    "note_gen_get_info",
]

if _NOTE_GEN_AVAILABLE:
    _logger.info("note-gen adapter configured")
else:
    _logger.debug("note-gen adapter not configured")
