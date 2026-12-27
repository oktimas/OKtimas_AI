"""i-have-adhd integration for OKTIMAS.

i-have-adhd (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ayghri/i-have-adhd

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('I_HAVE_ADHD_URL',)
_I_HAVE_ADHD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _I_HAVE_ADHD_ENDPOINT = _val
        break
_I_HAVE_ADHD_AVAILABLE = bool(_I_HAVE_ADHD_ENDPOINT)
_I_HAVE_ADHD_IMPORT_ERROR = None if _I_HAVE_ADHD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the i-have-adhd adapter"
)


_logger = logging.getLogger("oktimas.i_have_adhd")


def is_i_have_adhd_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _I_HAVE_ADHD_AVAILABLE


def i_have_adhd_memory_add(text: str, namespace: str = "i_have_adhd") -> str:
    """Store a note in the OKTIMAS memory layer under the i-have-adhd namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def i_have_adhd_memory_search(query: str, namespace: str = "i_have_adhd", k: int = 3) -> list:
    """Search OKTIMAS memory for i-have-adhd notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def i_have_adhd_get_info() -> dict:
    """Return i-have-adhd integration info for discovery/registry."""
    return {
        "name": "i-have-adhd",
        "repo": "https://github.com/ayghri/i-have-adhd",
        "license": "unverified",
        "kind": "adapter",
        "available": _I_HAVE_ADHD_AVAILABLE,
        "load_error": _I_HAVE_ADHD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_i_have_adhd_available",
            "i_have_adhd_memory_add",
            "i_have_adhd_memory_search",
        ],
    }


__all__ = [
    "is_i_have_adhd_available",
    "i_have_adhd_memory_add",
    "i_have_adhd_memory_search",
    "i_have_adhd_get_info",
]

if _I_HAVE_ADHD_AVAILABLE:
    _logger.info("i-have-adhd adapter configured")
else:
    _logger.debug("i-have-adhd adapter not configured")
