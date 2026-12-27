"""VirusTotal/yara integration for OKTIMAS.

VirusTotal/yara (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/virustotal/yara

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VIRUSTOTAL_YARA_URL',)
_VIRUSTOTAL_YARA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VIRUSTOTAL_YARA_ENDPOINT = _val
        break
_VIRUSTOTAL_YARA_AVAILABLE = bool(_VIRUSTOTAL_YARA_ENDPOINT)
_VIRUSTOTAL_YARA_IMPORT_ERROR = None if _VIRUSTOTAL_YARA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the VirusTotal/yara adapter"
)


_logger = logging.getLogger("oktimas.virustotal_yara")


def is_virustotal_yara_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VIRUSTOTAL_YARA_AVAILABLE


def virustotal_yara_memory_add(text: str, namespace: str = "virustotal_yara") -> str:
    """Store a note in the OKTIMAS memory layer under the VirusTotal/yara namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def virustotal_yara_memory_search(query: str, namespace: str = "virustotal_yara", k: int = 3) -> list:
    """Search OKTIMAS memory for VirusTotal/yara notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def virustotal_yara_get_info() -> dict:
    """Return VirusTotal/yara integration info for discovery/registry."""
    return {
        "name": "VirusTotal/yara",
        "repo": "https://github.com/virustotal/yara",
        "license": "unverified",
        "kind": "adapter",
        "available": _VIRUSTOTAL_YARA_AVAILABLE,
        "load_error": _VIRUSTOTAL_YARA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_virustotal_yara_available",
            "virustotal_yara_memory_add",
            "virustotal_yara_memory_search",
        ],
    }


__all__ = [
    "is_virustotal_yara_available",
    "virustotal_yara_memory_add",
    "virustotal_yara_memory_search",
    "virustotal_yara_get_info",
]

if _VIRUSTOTAL_YARA_AVAILABLE:
    _logger.info("VirusTotal/yara adapter configured")
else:
    _logger.debug("VirusTotal/yara adapter not configured")
