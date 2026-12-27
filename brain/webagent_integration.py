"""WebAgent integration for OKTIMAS.

WebAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alibaba-nlp/webagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEBAGENT_URL',)
_WEBAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEBAGENT_ENDPOINT = _val
        break
_WEBAGENT_AVAILABLE = bool(_WEBAGENT_ENDPOINT)
_WEBAGENT_IMPORT_ERROR = None if _WEBAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WebAgent adapter"
)


_logger = logging.getLogger("oktimas.webagent")


def is_webagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEBAGENT_AVAILABLE


def webagent_memory_add(text: str, namespace: str = "webagent") -> str:
    """Store a note in the OKTIMAS memory layer under the WebAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def webagent_memory_search(query: str, namespace: str = "webagent", k: int = 3) -> list:
    """Search OKTIMAS memory for WebAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def webagent_get_info() -> dict:
    """Return WebAgent integration info for discovery/registry."""
    return {
        "name": "WebAgent",
        "repo": "https://github.com/alibaba-nlp/webagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEBAGENT_AVAILABLE,
        "load_error": _WEBAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_webagent_available",
            "webagent_memory_add",
            "webagent_memory_search",
        ],
    }


__all__ = [
    "is_webagent_available",
    "webagent_memory_add",
    "webagent_memory_search",
    "webagent_get_info",
]

if _WEBAGENT_AVAILABLE:
    _logger.info("WebAgent adapter configured")
else:
    _logger.debug("WebAgent adapter not configured")
