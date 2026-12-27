"""mdolab/pyoptsparse integration for OKTIMAS.

mdolab/pyoptsparse (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mdolab/pyoptsparse

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MDOLAB_PYOPTSPARSE_URL',)
_MDOLAB_PYOPTSPARSE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MDOLAB_PYOPTSPARSE_ENDPOINT = _val
        break
_MDOLAB_PYOPTSPARSE_AVAILABLE = bool(_MDOLAB_PYOPTSPARSE_ENDPOINT)
_MDOLAB_PYOPTSPARSE_IMPORT_ERROR = None if _MDOLAB_PYOPTSPARSE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mdolab/pyoptsparse adapter"
)


_logger = logging.getLogger("oktimas.mdolab_pyoptsparse")


def is_mdolab_pyoptsparse_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MDOLAB_PYOPTSPARSE_AVAILABLE


def mdolab_pyoptsparse_memory_add(text: str, namespace: str = "mdolab_pyoptsparse") -> str:
    """Store a note in the OKTIMAS memory layer under the mdolab/pyoptsparse namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mdolab_pyoptsparse_memory_search(query: str, namespace: str = "mdolab_pyoptsparse", k: int = 3) -> list:
    """Search OKTIMAS memory for mdolab/pyoptsparse notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mdolab_pyoptsparse_get_info() -> dict:
    """Return mdolab/pyoptsparse integration info for discovery/registry."""
    return {
        "name": "mdolab/pyoptsparse",
        "repo": "https://github.com/mdolab/pyoptsparse",
        "license": "unverified",
        "kind": "adapter",
        "available": _MDOLAB_PYOPTSPARSE_AVAILABLE,
        "load_error": _MDOLAB_PYOPTSPARSE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mdolab_pyoptsparse_available",
            "mdolab_pyoptsparse_memory_add",
            "mdolab_pyoptsparse_memory_search",
        ],
    }


__all__ = [
    "is_mdolab_pyoptsparse_available",
    "mdolab_pyoptsparse_memory_add",
    "mdolab_pyoptsparse_memory_search",
    "mdolab_pyoptsparse_get_info",
]

if _MDOLAB_PYOPTSPARSE_AVAILABLE:
    _logger.info("mdolab/pyoptsparse adapter configured")
else:
    _logger.debug("mdolab/pyoptsparse adapter not configured")
