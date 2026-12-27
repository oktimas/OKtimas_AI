"""pinecone-py integration for OKTIMAS.

pinecone-py (unverified) [1533] — optional Python package bridge with OKTIMAS memory.
https://github.com/pinecone-io/python-sdk

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_PINECONE_PYTHON_CLIENT_AVAILABLE = False
_PINECONE_PYTHON_CLIENT_IMPORT_ERROR = None
try:
    import pinecone  # type: ignore
    _PINECONE_PYTHON_CLIENT_AVAILABLE = True
    _PINECONE_PYTHON_CLIENT_IMPORT_ERROR = None
except BaseException as exc:
    _PINECONE_PYTHON_CLIENT_AVAILABLE = False
    _PINECONE_PYTHON_CLIENT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.pinecone_python_client")
_ENV_REQUIRED = ()


def is_pinecone_python_client_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _PINECONE_PYTHON_CLIENT_AVAILABLE


def pinecone_python_client_memory_add(text: str, namespace: str = "pinecone_python_client") -> str:
    """Store a note in the OKTIMAS memory layer under the pinecone-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pinecone_python_client_memory_search(query: str, namespace: str = "pinecone_python_client", k: int = 3) -> list:
    """Search OKTIMAS memory for pinecone-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pinecone_python_client_get_info() -> dict:
    """Return pinecone-py integration info for discovery/registry."""
    info = {
        "name": "pinecone-py",
        "repo": "https://github.com/pinecone-io/python-sdk",
        "license": "unverified",
        "package": "pinecone",
        "available": _PINECONE_PYTHON_CLIENT_AVAILABLE,
        "load_error": _PINECONE_PYTHON_CLIENT_IMPORT_ERROR,
        "capabilities": [
            "is_pinecone_python_client_available",
            "pinecone_python_client_memory_add",
            "pinecone_python_client_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_pinecone_python_client_available",
    "pinecone_python_client_memory_add",
    "pinecone_python_client_memory_search",
    "pinecone_python_client_get_info",
]

if _PINECONE_PYTHON_CLIENT_AVAILABLE:
    _logger.info("pinecone-py integration loaded")
else:
    _logger.debug("pinecone-py not available - no-op bridge")
