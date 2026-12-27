"""ADK Java integration for OKTIMAS.

ADK Java (unverified) [288] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/adk-java

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADK_JAVA_URL',)
_ADK_JAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADK_JAVA_ENDPOINT = _val
        break
_ADK_JAVA_AVAILABLE = bool(_ADK_JAVA_ENDPOINT)
_ADK_JAVA_IMPORT_ERROR = None if _ADK_JAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ADK Java adapter"
)


_logger = logging.getLogger("oktimas.adk_java")


def is_adk_java_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADK_JAVA_AVAILABLE


def adk_java_memory_add(text: str, namespace: str = "adk_java") -> str:
    """Store a note in the OKTIMAS memory layer under the ADK Java namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adk_java_memory_search(query: str, namespace: str = "adk_java", k: int = 3) -> list:
    """Search OKTIMAS memory for ADK Java notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adk_java_get_info() -> dict:
    """Return ADK Java integration info for discovery/registry."""
    return {
        "name": "ADK Java",
        "repo": "https://github.com/google/adk-java",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADK_JAVA_AVAILABLE,
        "load_error": _ADK_JAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adk_java_available",
            "adk_java_memory_add",
            "adk_java_memory_search",
        ],
    }


__all__ = [
    "is_adk_java_available",
    "adk_java_memory_add",
    "adk_java_memory_search",
    "adk_java_get_info",
]

if _ADK_JAVA_AVAILABLE:
    _logger.info("ADK Java adapter configured")
else:
    _logger.debug("ADK Java adapter not configured")
