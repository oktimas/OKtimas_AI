"""codex integration for OKTIMAS.

codex (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openai/codex

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAI_CODEX_URL',)
_OPENAI_CODEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAI_CODEX_ENDPOINT = _val
        break
_OPENAI_CODEX_AVAILABLE = bool(_OPENAI_CODEX_ENDPOINT)
_OPENAI_CODEX_IMPORT_ERROR = None if _OPENAI_CODEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the codex adapter"
)


_logger = logging.getLogger("oktimas.openai_codex")


def is_openai_codex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAI_CODEX_AVAILABLE


def openai_codex_memory_add(text: str, namespace: str = "openai_codex") -> str:
    """Store a note in the OKTIMAS memory layer under the codex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_codex_memory_search(query: str, namespace: str = "openai_codex", k: int = 3) -> list:
    """Search OKTIMAS memory for codex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_codex_get_info() -> dict:
    """Return codex integration info for discovery/registry."""
    return {
        "name": "codex",
        "repo": "https://github.com/openai/codex",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENAI_CODEX_AVAILABLE,
        "load_error": _OPENAI_CODEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openai_codex_available",
            "openai_codex_memory_add",
            "openai_codex_memory_search",
        ],
    }


__all__ = [
    "is_openai_codex_available",
    "openai_codex_memory_add",
    "openai_codex_memory_search",
    "openai_codex_get_info",
]

if _OPENAI_CODEX_AVAILABLE:
    _logger.info("codex adapter configured")
else:
    _logger.debug("codex adapter not configured")
