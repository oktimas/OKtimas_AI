"""android-ad-cleaner integration for OKTIMAS.

android-ad-cleaner (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/rddmwmddr/android-ad-cleaner

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANDROID_AD_CLEANER_URL',)
_ANDROID_AD_CLEANER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANDROID_AD_CLEANER_ENDPOINT = _val
        break
_ANDROID_AD_CLEANER_AVAILABLE = bool(_ANDROID_AD_CLEANER_ENDPOINT)
_ANDROID_AD_CLEANER_IMPORT_ERROR = None if _ANDROID_AD_CLEANER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the android-ad-cleaner adapter"
)


_logger = logging.getLogger("oktimas.android_ad_cleaner")


def is_android_ad_cleaner_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANDROID_AD_CLEANER_AVAILABLE


def android_ad_cleaner_memory_add(text: str, namespace: str = "android_ad_cleaner") -> str:
    """Store a note in the OKTIMAS memory layer under the android-ad-cleaner namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def android_ad_cleaner_memory_search(query: str, namespace: str = "android_ad_cleaner", k: int = 3) -> list:
    """Search OKTIMAS memory for android-ad-cleaner notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def android_ad_cleaner_get_info() -> dict:
    """Return android-ad-cleaner integration info for discovery/registry."""
    return {
        "name": "android-ad-cleaner",
        "repo": "https://github.com/rddmwmddr/android-ad-cleaner",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANDROID_AD_CLEANER_AVAILABLE,
        "load_error": _ANDROID_AD_CLEANER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_android_ad_cleaner_available",
            "android_ad_cleaner_memory_add",
            "android_ad_cleaner_memory_search",
        ],
    }


__all__ = [
    "is_android_ad_cleaner_available",
    "android_ad_cleaner_memory_add",
    "android_ad_cleaner_memory_search",
    "android_ad_cleaner_get_info",
]

if _ANDROID_AD_CLEANER_AVAILABLE:
    _logger.info("android-ad-cleaner adapter configured")
else:
    _logger.debug("android-ad-cleaner adapter not configured")
