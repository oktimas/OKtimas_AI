"""MindfulnessAtTheComputer/mindfulness-at-the-computer integration for OKTIMAS.

MindfulnessAtTheComputer/mindfulness-at-the-computer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mindfulnessatthecomputer/mindfulness-at-the-computer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_URL',)
_MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_ENDPOINT = _val
        break
_MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_AVAILABLE = bool(_MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_ENDPOINT)
_MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_IMPORT_ERROR = None if _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MindfulnessAtTheComputer/mindfulness-at-the-computer adapter"
)


_logger = logging.getLogger("oktimas.mindfulnessatthecomputer_mindfulness_at_the_computer")


def is_mindfulnessatthecomputer_mindfulness_at_the_computer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_AVAILABLE


def mindfulnessatthecomputer_mindfulness_at_the_computer_memory_add(text: str, namespace: str = "mindfulnessatthecomputer_mindfulness_at_the_computer") -> str:
    """Store a note in the OKTIMAS memory layer under the MindfulnessAtTheComputer/mindfulness-at-the-computer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mindfulnessatthecomputer_mindfulness_at_the_computer_memory_search(query: str, namespace: str = "mindfulnessatthecomputer_mindfulness_at_the_computer", k: int = 3) -> list:
    """Search OKTIMAS memory for MindfulnessAtTheComputer/mindfulness-at-the-computer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mindfulnessatthecomputer_mindfulness_at_the_computer_get_info() -> dict:
    """Return MindfulnessAtTheComputer/mindfulness-at-the-computer integration info for discovery/registry."""
    return {
        "name": "MindfulnessAtTheComputer/mindfulness-at-the-computer",
        "repo": "https://github.com/mindfulnessatthecomputer/mindfulness-at-the-computer",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_AVAILABLE,
        "load_error": _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mindfulnessatthecomputer_mindfulness_at_the_computer_available",
            "mindfulnessatthecomputer_mindfulness_at_the_computer_memory_add",
            "mindfulnessatthecomputer_mindfulness_at_the_computer_memory_search",
        ],
    }


__all__ = [
    "is_mindfulnessatthecomputer_mindfulness_at_the_computer_available",
    "mindfulnessatthecomputer_mindfulness_at_the_computer_memory_add",
    "mindfulnessatthecomputer_mindfulness_at_the_computer_memory_search",
    "mindfulnessatthecomputer_mindfulness_at_the_computer_get_info",
]

if _MINDFULNESSATTHECOMPUTER_MINDFULNESS_AT_THE_COMPUTER_AVAILABLE:
    _logger.info("MindfulnessAtTheComputer/mindfulness-at-the-computer adapter configured")
else:
    _logger.debug("MindfulnessAtTheComputer/mindfulness-at-the-computer adapter not configured")
