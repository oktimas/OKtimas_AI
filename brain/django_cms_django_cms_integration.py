"""django-cms/django-cms integration for OKTIMAS.

django-cms/django-cms (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/django-cms/django-cms

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('DJANGO_CMS_DJANGO_CMS_URL',)
_DJANGO_CMS_DJANGO_CMS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _DJANGO_CMS_DJANGO_CMS_ENDPOINT = _val
        break
_DJANGO_CMS_DJANGO_CMS_AVAILABLE = bool(_DJANGO_CMS_DJANGO_CMS_ENDPOINT)
_DJANGO_CMS_DJANGO_CMS_IMPORT_ERROR = None if _DJANGO_CMS_DJANGO_CMS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the django-cms/django-cms adapter"
)


_logger = logging.getLogger("oktimas.django_cms_django_cms")


def is_django_cms_django_cms_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _DJANGO_CMS_DJANGO_CMS_AVAILABLE


def django_cms_django_cms_memory_add(text: str, namespace: str = "django_cms_django_cms") -> str:
    """Store a note in the OKTIMAS memory layer under the django-cms/django-cms namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def django_cms_django_cms_memory_search(query: str, namespace: str = "django_cms_django_cms", k: int = 3) -> list:
    """Search OKTIMAS memory for django-cms/django-cms notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def django_cms_django_cms_get_info() -> dict:
    """Return django-cms/django-cms integration info for discovery/registry."""
    return {
        "name": "django-cms/django-cms",
        "repo": "https://github.com/django-cms/django-cms",
        "license": "unverified",
        "kind": "adapter",
        "available": _DJANGO_CMS_DJANGO_CMS_AVAILABLE,
        "load_error": _DJANGO_CMS_DJANGO_CMS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_django_cms_django_cms_available",
            "django_cms_django_cms_memory_add",
            "django_cms_django_cms_memory_search",
        ],
    }


__all__ = [
    "is_django_cms_django_cms_available",
    "django_cms_django_cms_memory_add",
    "django_cms_django_cms_memory_search",
    "django_cms_django_cms_get_info",
]

if _DJANGO_CMS_DJANGO_CMS_AVAILABLE:
    _logger.info("django-cms/django-cms adapter configured")
else:
    _logger.debug("django-cms/django-cms adapter not configured")
