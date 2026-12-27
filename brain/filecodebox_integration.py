"""FileCodeBox integration for OKTIMAS.

FileCodeBox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vastsa/filecodebox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FILECODEBOX_URL',)
_FILECODEBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FILECODEBOX_ENDPOINT = _val
        break
_FILECODEBOX_AVAILABLE = bool(_FILECODEBOX_ENDPOINT)
_FILECODEBOX_IMPORT_ERROR = None if _FILECODEBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FileCodeBox adapter"
)


_logger = logging.getLogger("oktimas.filecodebox")


def is_filecodebox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FILECODEBOX_AVAILABLE


def filecodebox_memory_add(text: str, namespace: str = "filecodebox") -> str:
    """Store a note in the OKTIMAS memory layer under the FileCodeBox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def filecodebox_memory_search(query: str, namespace: str = "filecodebox", k: int = 3) -> list:
    """Search OKTIMAS memory for FileCodeBox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def filecodebox_get_info() -> dict:
    """Return FileCodeBox integration info for discovery/registry."""
    return {
        "name": "FileCodeBox",
        "repo": "https://github.com/vastsa/filecodebox",
        "license": "unverified",
        "kind": "adapter",
        "available": _FILECODEBOX_AVAILABLE,
        "load_error": _FILECODEBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_filecodebox_available",
            "filecodebox_memory_add",
            "filecodebox_memory_search",
        ],
    }


__all__ = [
    "is_filecodebox_available",
    "filecodebox_memory_add",
    "filecodebox_memory_search",
    "filecodebox_get_info",
]

if _FILECODEBOX_AVAILABLE:
    _logger.info("FileCodeBox adapter configured")
else:
    _logger.debug("FileCodeBox adapter not configured")
