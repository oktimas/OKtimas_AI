"""dsh-infinite-gen-5 integration for OKTIMAS.

dsh-infinite-gen-5 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/minglink/dsh-infinite-gen-5

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DSH_INFINITE_GEN_5_URL',)
_DSH_INFINITE_GEN_5_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DSH_INFINITE_GEN_5_ENDPOINT = _val
        break
_DSH_INFINITE_GEN_5_AVAILABLE = bool(_DSH_INFINITE_GEN_5_ENDPOINT)
_DSH_INFINITE_GEN_5_IMPORT_ERROR = None if _DSH_INFINITE_GEN_5_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the dsh-infinite-gen-5 adapter"
)


_logger = logging.getLogger("oktimas.dsh_infinite_gen_5")


def is_dsh_infinite_gen_5_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DSH_INFINITE_GEN_5_AVAILABLE


def dsh_infinite_gen_5_memory_add(text: str, namespace: str = "dsh_infinite_gen_5") -> str:
    """Store a note in the OKTIMAS memory layer under the dsh-infinite-gen-5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def dsh_infinite_gen_5_memory_search(query: str, namespace: str = "dsh_infinite_gen_5", k: int = 3) -> list:
    """Search OKTIMAS memory for dsh-infinite-gen-5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def dsh_infinite_gen_5_get_info() -> dict:
    """Return dsh-infinite-gen-5 integration info for discovery/registry."""
    return {
        "name": "dsh-infinite-gen-5",
        "repo": "https://github.com/minglink/dsh-infinite-gen-5",
        "license": "unverified",
        "kind": "adapter",
        "available": _DSH_INFINITE_GEN_5_AVAILABLE,
        "load_error": _DSH_INFINITE_GEN_5_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_dsh_infinite_gen_5_available",
            "dsh_infinite_gen_5_memory_add",
            "dsh_infinite_gen_5_memory_search",
        ],
    }


__all__ = [
    "is_dsh_infinite_gen_5_available",
    "dsh_infinite_gen_5_memory_add",
    "dsh_infinite_gen_5_memory_search",
    "dsh_infinite_gen_5_get_info",
]

if _DSH_INFINITE_GEN_5_AVAILABLE:
    _logger.info("dsh-infinite-gen-5 adapter configured")
else:
    _logger.debug("dsh-infinite-gen-5 adapter not configured")
