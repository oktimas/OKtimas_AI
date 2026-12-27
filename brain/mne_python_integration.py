"""MNE-Python integration for OKTIMAS.

MNE-Python (OSI Approved) [942] — optional Python package bridge with OKTIMAS memory.
https://github.com/mne-tools/mne-python

License: OSI Approved. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MNE_PYTHON_AVAILABLE = False
_MNE_PYTHON_IMPORT_ERROR = None
try:
    import mne  # type: ignore
    _MNE_PYTHON_AVAILABLE = True
    _MNE_PYTHON_IMPORT_ERROR = None
except BaseException as exc:
    _MNE_PYTHON_AVAILABLE = False
    _MNE_PYTHON_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.mne_python")
_ENV_REQUIRED = ()


def is_mne_python_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MNE_PYTHON_AVAILABLE


def mne_python_memory_add(text: str, namespace: str = "mne_python") -> str:
    """Store a note in the OKTIMAS memory layer under the MNE-Python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mne_python_memory_search(query: str, namespace: str = "mne_python", k: int = 3) -> list:
    """Search OKTIMAS memory for MNE-Python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mne_python_get_info() -> dict:
    """Return MNE-Python integration info for discovery/registry."""
    info = {
        "name": "MNE-Python",
        "repo": "https://github.com/mne-tools/mne-python",
        "license": "OSI Approved",
        "package": "mne",
        "available": _MNE_PYTHON_AVAILABLE,
        "load_error": _MNE_PYTHON_IMPORT_ERROR,
        "capabilities": [
            "is_mne_python_available",
            "mne_python_memory_add",
            "mne_python_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_mne_python_available",
    "mne_python_memory_add",
    "mne_python_memory_search",
    "mne_python_get_info",
]

if _MNE_PYTHON_AVAILABLE:
    _logger.info("MNE-Python integration loaded")
else:
    _logger.debug("MNE-Python not available - no-op bridge")
