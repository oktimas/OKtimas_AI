"""llm_interview_note integration for OKTIMAS.

llm_interview_note (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wdndev/llm_interview_note

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LLM_INTERVIEW_NOTE_URL',)
_LLM_INTERVIEW_NOTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LLM_INTERVIEW_NOTE_ENDPOINT = _val
        break
_LLM_INTERVIEW_NOTE_AVAILABLE = bool(_LLM_INTERVIEW_NOTE_ENDPOINT)
_LLM_INTERVIEW_NOTE_IMPORT_ERROR = None if _LLM_INTERVIEW_NOTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the llm_interview_note adapter"
)


_logger = logging.getLogger("oktimas.llm_interview_note")


def is_llm_interview_note_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LLM_INTERVIEW_NOTE_AVAILABLE


def llm_interview_note_memory_add(text: str, namespace: str = "llm_interview_note") -> str:
    """Store a note in the OKTIMAS memory layer under the llm_interview_note namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def llm_interview_note_memory_search(query: str, namespace: str = "llm_interview_note", k: int = 3) -> list:
    """Search OKTIMAS memory for llm_interview_note notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def llm_interview_note_get_info() -> dict:
    """Return llm_interview_note integration info for discovery/registry."""
    return {
        "name": "llm_interview_note",
        "repo": "https://github.com/wdndev/llm_interview_note",
        "license": "unverified",
        "kind": "adapter",
        "available": _LLM_INTERVIEW_NOTE_AVAILABLE,
        "load_error": _LLM_INTERVIEW_NOTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_llm_interview_note_available",
            "llm_interview_note_memory_add",
            "llm_interview_note_memory_search",
        ],
    }


__all__ = [
    "is_llm_interview_note_available",
    "llm_interview_note_memory_add",
    "llm_interview_note_memory_search",
    "llm_interview_note_get_info",
]

if _LLM_INTERVIEW_NOTE_AVAILABLE:
    _logger.info("llm_interview_note adapter configured")
else:
    _logger.debug("llm_interview_note adapter not configured")
