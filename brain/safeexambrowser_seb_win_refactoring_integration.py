"""SafeExamBrowser/seb-win-refactoring integration for OKTIMAS.

SafeExamBrowser/seb-win-refactoring (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SafeExamBrowser/seb-win-refactoring

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAFEEXAMBROWSER_SEB_WIN_REFACTORING_URL',)
_SAFEEXAMBROWSER_SEB_WIN_REFACTORING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_ENDPOINT = _val
        break
_SAFEEXAMBROWSER_SEB_WIN_REFACTORING_AVAILABLE = bool(_SAFEEXAMBROWSER_SEB_WIN_REFACTORING_ENDPOINT)
_SAFEEXAMBROWSER_SEB_WIN_REFACTORING_IMPORT_ERROR = None if _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SafeExamBrowser/seb-win-refactoring adapter"
)


_logger = logging.getLogger("oktimas.safeexambrowser_seb_win_refactoring")


def is_safeexambrowser_seb_win_refactoring_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_AVAILABLE


def safeexambrowser_seb_win_refactoring_memory_add(text: str, namespace: str = "safeexambrowser_seb_win_refactoring") -> str:
    """Store a note in the OKTIMAS memory layer under the SafeExamBrowser/seb-win-refactoring namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def safeexambrowser_seb_win_refactoring_memory_search(query: str, namespace: str = "safeexambrowser_seb_win_refactoring", k: int = 3) -> list:
    """Search OKTIMAS memory for SafeExamBrowser/seb-win-refactoring notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def safeexambrowser_seb_win_refactoring_get_info() -> dict:
    """Return SafeExamBrowser/seb-win-refactoring integration info for discovery/registry."""
    return {
        "name": "SafeExamBrowser/seb-win-refactoring",
        "repo": "https://github.com/SafeExamBrowser/seb-win-refactoring",
        "license": "unverified",
        "kind": "adapter",
        "available": _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_AVAILABLE,
        "load_error": _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_safeexambrowser_seb_win_refactoring_available",
            "safeexambrowser_seb_win_refactoring_memory_add",
            "safeexambrowser_seb_win_refactoring_memory_search",
        ],
    }


__all__ = [
    "is_safeexambrowser_seb_win_refactoring_available",
    "safeexambrowser_seb_win_refactoring_memory_add",
    "safeexambrowser_seb_win_refactoring_memory_search",
    "safeexambrowser_seb_win_refactoring_get_info",
]

if _SAFEEXAMBROWSER_SEB_WIN_REFACTORING_AVAILABLE:
    _logger.info("SafeExamBrowser/seb-win-refactoring adapter configured")
else:
    _logger.debug("SafeExamBrowser/seb-win-refactoring adapter not configured")
