"""Miniscope/DAQ-QT-Software integration for OKTIMAS.

Miniscope/DAQ-QT-Software (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/miniscope/daq-qt-software

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MINISCOPE_DAQ_QT_SOFTWARE_URL',)
_MINISCOPE_DAQ_QT_SOFTWARE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MINISCOPE_DAQ_QT_SOFTWARE_ENDPOINT = _val
        break
_MINISCOPE_DAQ_QT_SOFTWARE_AVAILABLE = bool(_MINISCOPE_DAQ_QT_SOFTWARE_ENDPOINT)
_MINISCOPE_DAQ_QT_SOFTWARE_IMPORT_ERROR = None if _MINISCOPE_DAQ_QT_SOFTWARE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Miniscope/DAQ-QT-Software adapter"
)


_logger = logging.getLogger("oktimas.miniscope_daq_qt_software")


def is_miniscope_daq_qt_software_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MINISCOPE_DAQ_QT_SOFTWARE_AVAILABLE


def miniscope_daq_qt_software_memory_add(text: str, namespace: str = "miniscope_daq_qt_software") -> str:
    """Store a note in the OKTIMAS memory layer under the Miniscope/DAQ-QT-Software namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def miniscope_daq_qt_software_memory_search(query: str, namespace: str = "miniscope_daq_qt_software", k: int = 3) -> list:
    """Search OKTIMAS memory for Miniscope/DAQ-QT-Software notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def miniscope_daq_qt_software_get_info() -> dict:
    """Return Miniscope/DAQ-QT-Software integration info for discovery/registry."""
    return {
        "name": "Miniscope/DAQ-QT-Software",
        "repo": "https://github.com/miniscope/daq-qt-software",
        "license": "unverified",
        "kind": "adapter",
        "available": _MINISCOPE_DAQ_QT_SOFTWARE_AVAILABLE,
        "load_error": _MINISCOPE_DAQ_QT_SOFTWARE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_miniscope_daq_qt_software_available",
            "miniscope_daq_qt_software_memory_add",
            "miniscope_daq_qt_software_memory_search",
        ],
    }


__all__ = [
    "is_miniscope_daq_qt_software_available",
    "miniscope_daq_qt_software_memory_add",
    "miniscope_daq_qt_software_memory_search",
    "miniscope_daq_qt_software_get_info",
]

if _MINISCOPE_DAQ_QT_SOFTWARE_AVAILABLE:
    _logger.info("Miniscope/DAQ-QT-Software adapter configured")
else:
    _logger.debug("Miniscope/DAQ-QT-Software adapter not configured")
