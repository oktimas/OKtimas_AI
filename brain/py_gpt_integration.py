"""py-gpt integration for OKTIMAS.

py-gpt (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/szczyglis-dev/py-gpt

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PY_GPT_URL',)
_PY_GPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PY_GPT_ENDPOINT = _val
        break
_PY_GPT_AVAILABLE = bool(_PY_GPT_ENDPOINT)
_PY_GPT_IMPORT_ERROR = None if _PY_GPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the py-gpt adapter"
)


_logger = logging.getLogger("oktimas.py_gpt")


def is_py_gpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PY_GPT_AVAILABLE


def py_gpt_memory_add(text: str, namespace: str = "py_gpt") -> str:
    """Store a note in the OKTIMAS memory layer under the py-gpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def py_gpt_memory_search(query: str, namespace: str = "py_gpt", k: int = 3) -> list:
    """Search OKTIMAS memory for py-gpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def py_gpt_get_info() -> dict:
    """Return py-gpt integration info for discovery/registry."""
    return {
        "name": "py-gpt",
        "repo": "https://github.com/szczyglis-dev/py-gpt",
        "license": "unverified",
        "kind": "adapter",
        "available": _PY_GPT_AVAILABLE,
        "load_error": _PY_GPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_py_gpt_available",
            "py_gpt_memory_add",
            "py_gpt_memory_search",
        ],
    }


__all__ = [
    "is_py_gpt_available",
    "py_gpt_memory_add",
    "py_gpt_memory_search",
    "py_gpt_get_info",
]

if _PY_GPT_AVAILABLE:
    _logger.info("py-gpt adapter configured")
else:
    _logger.debug("py-gpt adapter not configured")
