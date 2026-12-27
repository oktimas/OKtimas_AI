"""VirusTotal/yara-python integration for OKTIMAS.

VirusTotal/yara-python (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/VirusTotal/yara-python

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIRUSTOTAL_YARA_PYTHON_URL',)
_VIRUSTOTAL_YARA_PYTHON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIRUSTOTAL_YARA_PYTHON_ENDPOINT = _val
        break
_VIRUSTOTAL_YARA_PYTHON_AVAILABLE = bool(_VIRUSTOTAL_YARA_PYTHON_ENDPOINT)
_VIRUSTOTAL_YARA_PYTHON_IMPORT_ERROR = None if _VIRUSTOTAL_YARA_PYTHON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VirusTotal/yara-python adapter"
)


_logger = logging.getLogger("oktimas.virustotal_yara_python")


def is_virustotal_yara_python_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIRUSTOTAL_YARA_PYTHON_AVAILABLE


def virustotal_yara_python_memory_add(text: str, namespace: str = "virustotal_yara_python") -> str:
    """Store a note in the OKTIMAS memory layer under the VirusTotal/yara-python namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def virustotal_yara_python_memory_search(query: str, namespace: str = "virustotal_yara_python", k: int = 3) -> list:
    """Search OKTIMAS memory for VirusTotal/yara-python notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def virustotal_yara_python_get_info() -> dict:
    """Return VirusTotal/yara-python integration info for discovery/registry."""
    return {
        "name": "VirusTotal/yara-python",
        "repo": "https://github.com/VirusTotal/yara-python",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIRUSTOTAL_YARA_PYTHON_AVAILABLE,
        "load_error": _VIRUSTOTAL_YARA_PYTHON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_virustotal_yara_python_available",
            "virustotal_yara_python_memory_add",
            "virustotal_yara_python_memory_search",
        ],
    }


__all__ = [
    "is_virustotal_yara_python_available",
    "virustotal_yara_python_memory_add",
    "virustotal_yara_python_memory_search",
    "virustotal_yara_python_get_info",
]

if _VIRUSTOTAL_YARA_PYTHON_AVAILABLE:
    _logger.info("VirusTotal/yara-python adapter configured")
else:
    _logger.debug("VirusTotal/yara-python adapter not configured")
