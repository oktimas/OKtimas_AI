"""Resume-Matcher integration for OKTIMAS.

Resume-Matcher (unverified) [1339] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/srbhr/Resume-Matcher

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RESUME_MATCHER_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESUME_MATCHER_2_ENDPOINT = _val
        break
_RESUME_MATCHER_2_AVAILABLE = bool(_RESUME_MATCHER_2_ENDPOINT)
_RESUME_MATCHER_2_IMPORT_ERROR = None if _RESUME_MATCHER_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Resume-Matcher adapter"
)


_logger = logging.getLogger("oktimas.resume_matcher_2")


def is_resume_matcher_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESUME_MATCHER_2_AVAILABLE


def resume_matcher_2_memory_add(text: str, namespace: str = "resume_matcher_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Resume-Matcher namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def resume_matcher_2_memory_search(query: str, namespace: str = "resume_matcher_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Resume-Matcher notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def resume_matcher_2_get_info() -> dict:
    """Return Resume-Matcher integration info for discovery/registry."""
    return {
        "name": "Resume-Matcher",
        "repo": "https://github.com/srbhr/Resume-Matcher",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESUME_MATCHER_2_AVAILABLE,
        "load_error": _RESUME_MATCHER_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_resume_matcher_2_available",
            "resume_matcher_2_memory_add",
            "resume_matcher_2_memory_search",
        ],
    }


__all__ = [
    "is_resume_matcher_2_available",
    "resume_matcher_2_memory_add",
    "resume_matcher_2_memory_search",
    "resume_matcher_2_get_info",
]

if _RESUME_MATCHER_2_AVAILABLE:
    _logger.info("Resume-Matcher adapter configured")
else:
    _logger.debug("Resume-Matcher adapter not configured")
