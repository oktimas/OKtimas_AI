"""jarsilio/android-scrambled-exif integration for OKTIMAS.

jarsilio/android-scrambled-exif (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jarsilio/android-scrambled-exif

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JARSILIO_ANDROID_SCRAMBLED_EXIF_URL',)
_JARSILIO_ANDROID_SCRAMBLED_EXIF_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JARSILIO_ANDROID_SCRAMBLED_EXIF_ENDPOINT = _val
        break
_JARSILIO_ANDROID_SCRAMBLED_EXIF_AVAILABLE = bool(_JARSILIO_ANDROID_SCRAMBLED_EXIF_ENDPOINT)
_JARSILIO_ANDROID_SCRAMBLED_EXIF_IMPORT_ERROR = None if _JARSILIO_ANDROID_SCRAMBLED_EXIF_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jarsilio/android-scrambled-exif adapter"
)


_logger = logging.getLogger("oktimas.jarsilio_android_scrambled_exif")


def is_jarsilio_android_scrambled_exif_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JARSILIO_ANDROID_SCRAMBLED_EXIF_AVAILABLE


def jarsilio_android_scrambled_exif_memory_add(text: str, namespace: str = "jarsilio_android_scrambled_exif") -> str:
    """Store a note in the OKTIMAS memory layer under the jarsilio/android-scrambled-exif namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jarsilio_android_scrambled_exif_memory_search(query: str, namespace: str = "jarsilio_android_scrambled_exif", k: int = 3) -> list:
    """Search OKTIMAS memory for jarsilio/android-scrambled-exif notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jarsilio_android_scrambled_exif_get_info() -> dict:
    """Return jarsilio/android-scrambled-exif integration info for discovery/registry."""
    return {
        "name": "jarsilio/android-scrambled-exif",
        "repo": "https://github.com/jarsilio/android-scrambled-exif",
        "license": "unverified",
        "kind": "adapter",
        "available": _JARSILIO_ANDROID_SCRAMBLED_EXIF_AVAILABLE,
        "load_error": _JARSILIO_ANDROID_SCRAMBLED_EXIF_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jarsilio_android_scrambled_exif_available",
            "jarsilio_android_scrambled_exif_memory_add",
            "jarsilio_android_scrambled_exif_memory_search",
        ],
    }


__all__ = [
    "is_jarsilio_android_scrambled_exif_available",
    "jarsilio_android_scrambled_exif_memory_add",
    "jarsilio_android_scrambled_exif_memory_search",
    "jarsilio_android_scrambled_exif_get_info",
]

if _JARSILIO_ANDROID_SCRAMBLED_EXIF_AVAILABLE:
    _logger.info("jarsilio/android-scrambled-exif adapter configured")
else:
    _logger.debug("jarsilio/android-scrambled-exif adapter not configured")
