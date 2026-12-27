"""bellingcat/telegram-phone-number-checker integration for OKTIMAS.

bellingcat/telegram-phone-number-checker (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/bellingcat/telegram-phone-number-checker

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_URL',)
_BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_ENDPOINT = _val
        break
_BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_AVAILABLE = bool(_BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_ENDPOINT)
_BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_IMPORT_ERROR = None if _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the bellingcat/telegram-phone-number-checker adapter"
)


_logger = logging.getLogger("oktimas.bellingcat_telegram_phone_number_checker")


def is_bellingcat_telegram_phone_number_checker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_AVAILABLE


def bellingcat_telegram_phone_number_checker_memory_add(text: str, namespace: str = "bellingcat_telegram_phone_number_checker") -> str:
    """Store a note in the OKTIMAS memory layer under the bellingcat/telegram-phone-number-checker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bellingcat_telegram_phone_number_checker_memory_search(query: str, namespace: str = "bellingcat_telegram_phone_number_checker", k: int = 3) -> list:
    """Search OKTIMAS memory for bellingcat/telegram-phone-number-checker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bellingcat_telegram_phone_number_checker_get_info() -> dict:
    """Return bellingcat/telegram-phone-number-checker integration info for discovery/registry."""
    return {
        "name": "bellingcat/telegram-phone-number-checker",
        "repo": "https://github.com/bellingcat/telegram-phone-number-checker",
        "license": "unverified",
        "kind": "adapter",
        "available": _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_AVAILABLE,
        "load_error": _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bellingcat_telegram_phone_number_checker_available",
            "bellingcat_telegram_phone_number_checker_memory_add",
            "bellingcat_telegram_phone_number_checker_memory_search",
        ],
    }


__all__ = [
    "is_bellingcat_telegram_phone_number_checker_available",
    "bellingcat_telegram_phone_number_checker_memory_add",
    "bellingcat_telegram_phone_number_checker_memory_search",
    "bellingcat_telegram_phone_number_checker_get_info",
]

if _BELLINGCAT_TELEGRAM_PHONE_NUMBER_CHECKER_AVAILABLE:
    _logger.info("bellingcat/telegram-phone-number-checker adapter configured")
else:
    _logger.debug("bellingcat/telegram-phone-number-checker adapter not configured")
