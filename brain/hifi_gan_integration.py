"""HiFi-GAN integration for OKTIMAS.

HiFi-GAN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jik876/hifi-gan

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HIFI_GAN_URL',)
_HIFI_GAN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HIFI_GAN_ENDPOINT = _val
        break
_HIFI_GAN_AVAILABLE = bool(_HIFI_GAN_ENDPOINT)
_HIFI_GAN_IMPORT_ERROR = None if _HIFI_GAN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HiFi-GAN adapter"
)


_logger = logging.getLogger("oktimas.hifi_gan")


def is_hifi_gan_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HIFI_GAN_AVAILABLE


def hifi_gan_memory_add(text: str, namespace: str = "hifi_gan") -> str:
    """Store a note in the OKTIMAS memory layer under the HiFi-GAN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hifi_gan_memory_search(query: str, namespace: str = "hifi_gan", k: int = 3) -> list:
    """Search OKTIMAS memory for HiFi-GAN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hifi_gan_get_info() -> dict:
    """Return HiFi-GAN integration info for discovery/registry."""
    return {
        "name": "HiFi-GAN",
        "repo": "https://github.com/jik876/hifi-gan",
        "license": "unverified",
        "kind": "adapter",
        "available": _HIFI_GAN_AVAILABLE,
        "load_error": _HIFI_GAN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hifi_gan_available",
            "hifi_gan_memory_add",
            "hifi_gan_memory_search",
        ],
    }


__all__ = [
    "is_hifi_gan_available",
    "hifi_gan_memory_add",
    "hifi_gan_memory_search",
    "hifi_gan_get_info",
]

if _HIFI_GAN_AVAILABLE:
    _logger.info("HiFi-GAN adapter configured")
else:
    _logger.debug("HiFi-GAN adapter not configured")
