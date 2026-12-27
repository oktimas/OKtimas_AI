"""adk-go integration for OKTIMAS.

adk-go (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/adk-go

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOOGLE_ADK_GO_URL',)
_GOOGLE_ADK_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOOGLE_ADK_GO_ENDPOINT = _val
        break
_GOOGLE_ADK_GO_AVAILABLE = bool(_GOOGLE_ADK_GO_ENDPOINT)
_GOOGLE_ADK_GO_IMPORT_ERROR = None if _GOOGLE_ADK_GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the adk-go adapter"
)


_logger = logging.getLogger("oktimas.google_adk_go")


def is_google_adk_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOOGLE_ADK_GO_AVAILABLE


def google_adk_go_memory_add(text: str, namespace: str = "google_adk_go") -> str:
    """Store a note in the OKTIMAS memory layer under the adk-go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def google_adk_go_memory_search(query: str, namespace: str = "google_adk_go", k: int = 3) -> list:
    """Search OKTIMAS memory for adk-go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def google_adk_go_get_info() -> dict:
    """Return adk-go integration info for discovery/registry."""
    return {
        "name": "adk-go",
        "repo": "https://github.com/google/adk-go",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GOOGLE_ADK_GO_AVAILABLE,
        "load_error": _GOOGLE_ADK_GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_google_adk_go_available",
            "google_adk_go_memory_add",
            "google_adk_go_memory_search",
        ],
    }


__all__ = [
    "is_google_adk_go_available",
    "google_adk_go_memory_add",
    "google_adk_go_memory_search",
    "google_adk_go_get_info",
]

if _GOOGLE_ADK_GO_AVAILABLE:
    _logger.info("adk-go adapter configured")
else:
    _logger.debug("adk-go adapter not configured")
