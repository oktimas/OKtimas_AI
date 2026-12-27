"""Paul-Graham-GPT integration for OKTIMAS.

Paul-Graham-GPT (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mckaywrigley/paul-graham-gpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PAUL_GRAHAM_GPT_URL',)
_PAUL_GRAHAM_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PAUL_GRAHAM_GPT_ENDPOINT = _val
        break
_PAUL_GRAHAM_GPT_AVAILABLE = bool(_PAUL_GRAHAM_GPT_ENDPOINT)
_PAUL_GRAHAM_GPT_IMPORT_ERROR = None if _PAUL_GRAHAM_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Paul-Graham-GPT adapter"
)


_logger = logging.getLogger("oktimas.paul_graham_gpt")


def is_paul_graham_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PAUL_GRAHAM_GPT_AVAILABLE


def paul_graham_gpt_memory_add(text: str, namespace: str = "paul_graham_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the Paul-Graham-GPT namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paul_graham_gpt_memory_search(query: str, namespace: str = "paul_graham_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for Paul-Graham-GPT notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paul_graham_gpt_get_info() -> dict:
    """Return Paul-Graham-GPT integration info for discovery/registry."""
    return {
        "name": "Paul-Graham-GPT",
        "repo": "https://github.com/mckaywrigley/paul-graham-gpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _PAUL_GRAHAM_GPT_AVAILABLE,
        "load_error": _PAUL_GRAHAM_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paul_graham_gpt_available",
            "paul_graham_gpt_memory_add",
            "paul_graham_gpt_memory_search",
        ],
    }


__all__ = [
    "is_paul_graham_gpt_available",
    "paul_graham_gpt_memory_add",
    "paul_graham_gpt_memory_search",
    "paul_graham_gpt_get_info",
]

if _PAUL_GRAHAM_GPT_AVAILABLE:
    _logger.info("Paul-Graham-GPT adapter configured")
else:
    _logger.debug("Paul-Graham-GPT adapter not configured")
