"""Google GenAI Python integration for OKTIMAS.

Google GenAI Python (Apache-2.0) [B104] — optional Python package bridge with OKTIMAS memory.
https://github.com/googleapis/python-genai

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_GOOGLE_GENAI_AVAILABLE = False
_GOOGLE_GENAI_IMPORT_ERROR = None
try:
    import google.genai  # type: ignore
    _GOOGLE_GENAI_AVAILABLE = True
    _GOOGLE_GENAI_IMPORT_ERROR = None
except Exception as exc:
    _GOOGLE_GENAI_AVAILABLE = False
    _GOOGLE_GENAI_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.google_genai")
_ENV_REQUIRED = ('GEMINI_API_KEY',)


def is_google_genai_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _GOOGLE_GENAI_AVAILABLE


def google_genai_memory_add(text: str, namespace: str = "google_genai") -> str:
    """Store a note in the OKTIMAS memory layer under the Google GenAI Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_genai_memory_search(query: str, namespace: str = "google_genai", k: int = 3) -> list:
    """Search OKTIMAS memory for Google GenAI Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_genai_get_info() -> dict:
    """Return Google GenAI Python integration info for discovery/registry."""
    info = {
        "name": "Google GenAI Python",
        "repo": "https://github.com/googleapis/python-genai",
        "license": "Apache-2.0",
        "package": "google-genai",
        "available": _GOOGLE_GENAI_AVAILABLE,
        "load_error": _GOOGLE_GENAI_IMPORT_ERROR,
        "capabilities": [
            "is_google_genai_available",
            "google_genai_memory_add",
            "google_genai_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_google_genai_available",
    "google_genai_memory_add",
    "google_genai_memory_search",
    "google_genai_get_info",
]

if _GOOGLE_GENAI_AVAILABLE:
    _logger.info("Google GenAI Python integration loaded")
else:
    _logger.debug("Google GenAI Python not available - no-op bridge")
