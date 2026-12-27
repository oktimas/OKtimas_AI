"""answer-me-with-html integration for OKTIMAS.

answer-me-with-html (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/qingyuna/answer-me-with-html

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANSWER_ME_WITH_HTML_URL',)
_ANSWER_ME_WITH_HTML_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANSWER_ME_WITH_HTML_ENDPOINT = _val
        break
_ANSWER_ME_WITH_HTML_AVAILABLE = bool(_ANSWER_ME_WITH_HTML_ENDPOINT)
_ANSWER_ME_WITH_HTML_IMPORT_ERROR = None if _ANSWER_ME_WITH_HTML_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the answer-me-with-html adapter"
)


_logger = logging.getLogger("oktimas.answer_me_with_html")


def is_answer_me_with_html_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANSWER_ME_WITH_HTML_AVAILABLE


def answer_me_with_html_memory_add(text: str, namespace: str = "answer_me_with_html") -> str:
    """Store a note in the OKTIMAS memory layer under the answer-me-with-html namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def answer_me_with_html_memory_search(query: str, namespace: str = "answer_me_with_html", k: int = 3) -> list:
    """Search OKTIMAS memory for answer-me-with-html notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def answer_me_with_html_get_info() -> dict:
    """Return answer-me-with-html integration info for discovery/registry."""
    return {
        "name": "answer-me-with-html",
        "repo": "https://github.com/qingyuna/answer-me-with-html",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANSWER_ME_WITH_HTML_AVAILABLE,
        "load_error": _ANSWER_ME_WITH_HTML_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_answer_me_with_html_available",
            "answer_me_with_html_memory_add",
            "answer_me_with_html_memory_search",
        ],
    }


__all__ = [
    "is_answer_me_with_html_available",
    "answer_me_with_html_memory_add",
    "answer_me_with_html_memory_search",
    "answer_me_with_html_get_info",
]

if _ANSWER_ME_WITH_HTML_AVAILABLE:
    _logger.info("answer-me-with-html adapter configured")
else:
    _logger.debug("answer-me-with-html adapter not configured")
