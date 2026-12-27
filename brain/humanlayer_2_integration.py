"""humanlayer integration for OKTIMAS.

humanlayer (unverified) [1436] — optional Python package bridge with OKTIMAS memory.
https://github.com/humanlayer/humanlayer

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HUMANLAYER_2_AVAILABLE: bool | None = None   # probed on first use, not at boot
_HUMANLAYER_2_IMPORT_ERROR = None


def _humanlayer_2_sdk() -> bool:
    """Probe (once) whether the humanlayer package can be imported."""
    global _HUMANLAYER_2_AVAILABLE, _HUMANLAYER_2_IMPORT_ERROR
    if _HUMANLAYER_2_AVAILABLE is None:
        try:
            import humanlayer  # type: ignore  # noqa: F401
            _HUMANLAYER_2_AVAILABLE = True
            _HUMANLAYER_2_IMPORT_ERROR = None
        except BaseException as exc:  # noqa: BLE001
            _HUMANLAYER_2_AVAILABLE = False
            _HUMANLAYER_2_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)
    return bool(_HUMANLAYER_2_AVAILABLE)


_logger = logging.getLogger("oktimas.humanlayer_2")
_ENV_REQUIRED = ()


def is_humanlayer_2_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _humanlayer_2_sdk()


def humanlayer_2_memory_add(text: str, namespace: str = "humanlayer_2") -> str:
    """Store a note in the OKTIMAS memory layer under the humanlayer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def humanlayer_2_memory_search(query: str, namespace: str = "humanlayer_2", k: int = 3) -> list:
    """Search OKTIMAS memory for humanlayer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def humanlayer_2_get_info() -> dict:
    """Return humanlayer integration info for discovery/registry."""
    info = {
        "name": "humanlayer",
        "repo": "https://github.com/humanlayer/humanlayer",
        "license": "unverified",
        "package": "humanlayer",
        "available": _humanlayer_2_sdk(),
        "load_error": _HUMANLAYER_2_IMPORT_ERROR,
        "capabilities": [
            "is_humanlayer_2_available",
            "humanlayer_2_memory_add",
            "humanlayer_2_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_humanlayer_2_available",
    "humanlayer_2_memory_add",
    "humanlayer_2_memory_search",
    "humanlayer_2_get_info",
]

if _HUMANLAYER_2_AVAILABLE is False:
    _logger.debug("humanlayer not available - no-op bridge")
elif _HUMANLAYER_2_AVAILABLE is True:
    _logger.debug("humanlayer already imported")
else:
    _logger.debug("humanlayer deferred until first use")
