"""gpt runner integration for OKTIMAS.

gpt runner (MIT) [58] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nicepkg/gpt-runner

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPT_RUNNER_URL',)
_GPT_RUNNER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_RUNNER_ENDPOINT = _val
        break
_GPT_RUNNER_AVAILABLE = bool(_GPT_RUNNER_ENDPOINT)
_GPT_RUNNER_IMPORT_ERROR = None if _GPT_RUNNER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gpt runner adapter"
)


_logger = logging.getLogger("oktimas.gpt_runner")


def is_gpt_runner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_RUNNER_AVAILABLE


def gpt_runner_memory_add(text: str, namespace: str = "gpt_runner") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt runner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_runner_memory_search(query: str, namespace: str = "gpt_runner", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt runner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_runner_get_info() -> dict:
    """Return gpt runner integration info for discovery/registry."""
    return {
        "name": "gpt runner",
        "repo": "https://github.com/nicepkg/gpt-runner",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPT_RUNNER_AVAILABLE,
        "load_error": _GPT_RUNNER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_runner_available",
            "gpt_runner_memory_add",
            "gpt_runner_memory_search",
        ],
    }


__all__ = [
    "is_gpt_runner_available",
    "gpt_runner_memory_add",
    "gpt_runner_memory_search",
    "gpt_runner_get_info",
]

if _GPT_RUNNER_AVAILABLE:
    _logger.info("gpt runner adapter configured")
else:
    _logger.debug("gpt runner adapter not configured")
