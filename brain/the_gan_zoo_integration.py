"""the-gan-zoo integration for OKTIMAS.

the-gan-zoo (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hindupuravinash/the-gan-zoo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THE_GAN_ZOO_URL',)
_THE_GAN_ZOO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THE_GAN_ZOO_ENDPOINT = _val
        break
_THE_GAN_ZOO_AVAILABLE = bool(_THE_GAN_ZOO_ENDPOINT)
_THE_GAN_ZOO_IMPORT_ERROR = None if _THE_GAN_ZOO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the the-gan-zoo adapter"
)


_logger = logging.getLogger("oktimas.the_gan_zoo")


def is_the_gan_zoo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THE_GAN_ZOO_AVAILABLE


def the_gan_zoo_memory_add(text: str, namespace: str = "the_gan_zoo") -> str:
    """Store a note in the OKTIMAS memory layer under the the-gan-zoo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def the_gan_zoo_memory_search(query: str, namespace: str = "the_gan_zoo", k: int = 3) -> list:
    """Search OKTIMAS memory for the-gan-zoo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def the_gan_zoo_get_info() -> dict:
    """Return the-gan-zoo integration info for discovery/registry."""
    return {
        "name": "the-gan-zoo",
        "repo": "https://github.com/hindupuravinash/the-gan-zoo",
        "license": "unverified",
        "kind": "adapter",
        "available": _THE_GAN_ZOO_AVAILABLE,
        "load_error": _THE_GAN_ZOO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_the_gan_zoo_available",
            "the_gan_zoo_memory_add",
            "the_gan_zoo_memory_search",
        ],
    }


__all__ = [
    "is_the_gan_zoo_available",
    "the_gan_zoo_memory_add",
    "the_gan_zoo_memory_search",
    "the_gan_zoo_get_info",
]

if _THE_GAN_ZOO_AVAILABLE:
    _logger.info("the-gan-zoo adapter configured")
else:
    _logger.debug("the-gan-zoo adapter not configured")
