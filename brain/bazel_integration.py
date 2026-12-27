"""Bazel integration for OKTIMAS.

Bazel (unverified) [382] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bazelbuild/bazel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BAZEL_URL',)
_BAZEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BAZEL_ENDPOINT = _val
        break
_BAZEL_AVAILABLE = bool(_BAZEL_ENDPOINT)
_BAZEL_IMPORT_ERROR = None if _BAZEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Bazel adapter"
)


_logger = logging.getLogger("oktimas.bazel")


def is_bazel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BAZEL_AVAILABLE


def bazel_memory_add(text: str, namespace: str = "bazel") -> str:
    """Store a note in the OKTIMAS memory layer under the Bazel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bazel_memory_search(query: str, namespace: str = "bazel", k: int = 3) -> list:
    """Search OKTIMAS memory for Bazel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bazel_get_info() -> dict:
    """Return Bazel integration info for discovery/registry."""
    return {
        "name": "Bazel",
        "repo": "https://github.com/bazelbuild/bazel",
        "license": "unverified",
        "kind": "adapter",
        "available": _BAZEL_AVAILABLE,
        "load_error": _BAZEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bazel_available",
            "bazel_memory_add",
            "bazel_memory_search",
        ],
    }


__all__ = [
    "is_bazel_available",
    "bazel_memory_add",
    "bazel_memory_search",
    "bazel_get_info",
]

if _BAZEL_AVAILABLE:
    _logger.info("Bazel adapter configured")
else:
    _logger.debug("Bazel adapter not configured")
