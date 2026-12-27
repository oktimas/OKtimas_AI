"""codex-chatgpt-web integration for OKTIMAS.

codex-chatgpt-web (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/miuuyy/codex-chatgpt-web

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEX_CHATGPT_WEB_URL',)
_CODEX_CHATGPT_WEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEX_CHATGPT_WEB_ENDPOINT = _val
        break
_CODEX_CHATGPT_WEB_AVAILABLE = bool(_CODEX_CHATGPT_WEB_ENDPOINT)
_CODEX_CHATGPT_WEB_IMPORT_ERROR = None if _CODEX_CHATGPT_WEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codex-chatgpt-web adapter"
)


_logger = logging.getLogger("oktimas.codex_chatgpt_web")


def is_codex_chatgpt_web_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEX_CHATGPT_WEB_AVAILABLE


def codex_chatgpt_web_memory_add(text: str, namespace: str = "codex_chatgpt_web") -> str:
    """Store a note in the OKTIMAS memory layer under the codex-chatgpt-web namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codex_chatgpt_web_memory_search(query: str, namespace: str = "codex_chatgpt_web", k: int = 3) -> list:
    """Search OKTIMAS memory for codex-chatgpt-web notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codex_chatgpt_web_get_info() -> dict:
    """Return codex-chatgpt-web integration info for discovery/registry."""
    return {
        "name": "codex-chatgpt-web",
        "repo": "https://github.com/miuuyy/codex-chatgpt-web",
        "license": "unverified",
        "kind": "adapter",
        "available": _CODEX_CHATGPT_WEB_AVAILABLE,
        "load_error": _CODEX_CHATGPT_WEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codex_chatgpt_web_available",
            "codex_chatgpt_web_memory_add",
            "codex_chatgpt_web_memory_search",
        ],
    }


__all__ = [
    "is_codex_chatgpt_web_available",
    "codex_chatgpt_web_memory_add",
    "codex_chatgpt_web_memory_search",
    "codex_chatgpt_web_get_info",
]

if _CODEX_CHATGPT_WEB_AVAILABLE:
    _logger.info("codex-chatgpt-web adapter configured")
else:
    _logger.debug("codex-chatgpt-web adapter not configured")
