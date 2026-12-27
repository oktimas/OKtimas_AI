"""resume-schema integration for OKTIMAS.

resume-schema (unverified) [1341] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jsonresume/resume-schema

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RESUME_SCHEMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RESUME_SCHEMA_ENDPOINT = _val
        break
_RESUME_SCHEMA_AVAILABLE = bool(_RESUME_SCHEMA_ENDPOINT)
_RESUME_SCHEMA_IMPORT_ERROR = None if _RESUME_SCHEMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the resume-schema adapter"
)


_logger = logging.getLogger("oktimas.resume_schema")


def is_resume_schema_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RESUME_SCHEMA_AVAILABLE


def resume_schema_memory_add(text: str, namespace: str = "resume_schema") -> str:
    """Store a note in the OKTIMAS memory layer under the resume-schema namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def resume_schema_memory_search(query: str, namespace: str = "resume_schema", k: int = 3) -> list:
    """Search OKTIMAS memory for resume-schema notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def resume_schema_get_info() -> dict:
    """Return resume-schema integration info for discovery/registry."""
    return {
        "name": "resume-schema",
        "repo": "https://github.com/jsonresume/resume-schema",
        "license": "unverified",
        "kind": "adapter",
        "available": _RESUME_SCHEMA_AVAILABLE,
        "load_error": _RESUME_SCHEMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_resume_schema_available",
            "resume_schema_memory_add",
            "resume_schema_memory_search",
        ],
    }


__all__ = [
    "is_resume_schema_available",
    "resume_schema_memory_add",
    "resume_schema_memory_search",
    "resume_schema_get_info",
]

if _RESUME_SCHEMA_AVAILABLE:
    _logger.info("resume-schema adapter configured")
else:
    _logger.debug("resume-schema adapter not configured")
