"""retorquere/zotero-better-bibtex integration for OKTIMAS.

retorquere/zotero-better-bibtex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/retorquere/zotero-better-bibtex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RETORQUERE_ZOTERO_BETTER_BIBTEX_URL',)
_RETORQUERE_ZOTERO_BETTER_BIBTEX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RETORQUERE_ZOTERO_BETTER_BIBTEX_ENDPOINT = _val
        break
_RETORQUERE_ZOTERO_BETTER_BIBTEX_AVAILABLE = bool(_RETORQUERE_ZOTERO_BETTER_BIBTEX_ENDPOINT)
_RETORQUERE_ZOTERO_BETTER_BIBTEX_IMPORT_ERROR = None if _RETORQUERE_ZOTERO_BETTER_BIBTEX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the retorquere/zotero-better-bibtex adapter"
)


_logger = logging.getLogger("oktimas.retorquere_zotero_better_bibtex")


def is_retorquere_zotero_better_bibtex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RETORQUERE_ZOTERO_BETTER_BIBTEX_AVAILABLE


def retorquere_zotero_better_bibtex_memory_add(text: str, namespace: str = "retorquere_zotero_better_bibtex") -> str:
    """Store a note in the OKTIMAS memory layer under the retorquere/zotero-better-bibtex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def retorquere_zotero_better_bibtex_memory_search(query: str, namespace: str = "retorquere_zotero_better_bibtex", k: int = 3) -> list:
    """Search OKTIMAS memory for retorquere/zotero-better-bibtex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def retorquere_zotero_better_bibtex_get_info() -> dict:
    """Return retorquere/zotero-better-bibtex integration info for discovery/registry."""
    return {
        "name": "retorquere/zotero-better-bibtex",
        "repo": "https://github.com/retorquere/zotero-better-bibtex",
        "license": "unverified",
        "kind": "adapter",
        "available": _RETORQUERE_ZOTERO_BETTER_BIBTEX_AVAILABLE,
        "load_error": _RETORQUERE_ZOTERO_BETTER_BIBTEX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_retorquere_zotero_better_bibtex_available",
            "retorquere_zotero_better_bibtex_memory_add",
            "retorquere_zotero_better_bibtex_memory_search",
        ],
    }


__all__ = [
    "is_retorquere_zotero_better_bibtex_available",
    "retorquere_zotero_better_bibtex_memory_add",
    "retorquere_zotero_better_bibtex_memory_search",
    "retorquere_zotero_better_bibtex_get_info",
]

if _RETORQUERE_ZOTERO_BETTER_BIBTEX_AVAILABLE:
    _logger.info("retorquere/zotero-better-bibtex adapter configured")
else:
    _logger.debug("retorquere/zotero-better-bibtex adapter not configured")
