"""libbpf/libbpf integration for OKTIMAS.

libbpf/libbpf (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/libbpf/libbpf

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIBBPF_LIBBPF_URL',)
_LIBBPF_LIBBPF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIBBPF_LIBBPF_ENDPOINT = _val
        break
_LIBBPF_LIBBPF_AVAILABLE = bool(_LIBBPF_LIBBPF_ENDPOINT)
_LIBBPF_LIBBPF_IMPORT_ERROR = None if _LIBBPF_LIBBPF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the libbpf/libbpf adapter"
)


_logger = logging.getLogger("oktimas.libbpf_libbpf")


def is_libbpf_libbpf_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIBBPF_LIBBPF_AVAILABLE


def libbpf_libbpf_memory_add(text: str, namespace: str = "libbpf_libbpf") -> str:
    """Store a note in the OKTIMAS memory layer under the libbpf/libbpf namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def libbpf_libbpf_memory_search(query: str, namespace: str = "libbpf_libbpf", k: int = 3) -> list:
    """Search OKTIMAS memory for libbpf/libbpf notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def libbpf_libbpf_get_info() -> dict:
    """Return libbpf/libbpf integration info for discovery/registry."""
    return {
        "name": "libbpf/libbpf",
        "repo": "https://github.com/libbpf/libbpf",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIBBPF_LIBBPF_AVAILABLE,
        "load_error": _LIBBPF_LIBBPF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_libbpf_libbpf_available",
            "libbpf_libbpf_memory_add",
            "libbpf_libbpf_memory_search",
        ],
    }


__all__ = [
    "is_libbpf_libbpf_available",
    "libbpf_libbpf_memory_add",
    "libbpf_libbpf_memory_search",
    "libbpf_libbpf_get_info",
]

if _LIBBPF_LIBBPF_AVAILABLE:
    _logger.info("libbpf/libbpf adapter configured")
else:
    _logger.debug("libbpf/libbpf adapter not configured")
