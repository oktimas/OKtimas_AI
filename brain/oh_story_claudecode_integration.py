"""oh-story-claudecode integration for OKTIMAS.

oh-story-claudecode (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zenstory-ai/oh-story-claudecode

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OH_STORY_CLAUDECODE_URL',)
_OH_STORY_CLAUDECODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OH_STORY_CLAUDECODE_ENDPOINT = _val
        break
_OH_STORY_CLAUDECODE_AVAILABLE = bool(_OH_STORY_CLAUDECODE_ENDPOINT)
_OH_STORY_CLAUDECODE_IMPORT_ERROR = None if _OH_STORY_CLAUDECODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the oh-story-claudecode adapter"
)


_logger = logging.getLogger("oktimas.oh_story_claudecode")


def is_oh_story_claudecode_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OH_STORY_CLAUDECODE_AVAILABLE


def oh_story_claudecode_memory_add(text: str, namespace: str = "oh_story_claudecode") -> str:
    """Store a note in the OKTIMAS memory layer under the oh-story-claudecode namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def oh_story_claudecode_memory_search(query: str, namespace: str = "oh_story_claudecode", k: int = 3) -> list:
    """Search OKTIMAS memory for oh-story-claudecode notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def oh_story_claudecode_get_info() -> dict:
    """Return oh-story-claudecode integration info for discovery/registry."""
    return {
        "name": "oh-story-claudecode",
        "repo": "https://github.com/zenstory-ai/oh-story-claudecode",
        "license": "unverified",
        "kind": "adapter",
        "available": _OH_STORY_CLAUDECODE_AVAILABLE,
        "load_error": _OH_STORY_CLAUDECODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_oh_story_claudecode_available",
            "oh_story_claudecode_memory_add",
            "oh_story_claudecode_memory_search",
        ],
    }


__all__ = [
    "is_oh_story_claudecode_available",
    "oh_story_claudecode_memory_add",
    "oh_story_claudecode_memory_search",
    "oh_story_claudecode_get_info",
]

if _OH_STORY_CLAUDECODE_AVAILABLE:
    _logger.info("oh-story-claudecode adapter configured")
else:
    _logger.debug("oh-story-claudecode adapter not configured")
