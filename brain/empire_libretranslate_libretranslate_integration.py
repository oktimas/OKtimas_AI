"""LibreTranslate integration for OKTIMAS (9273/550) — i18n.

Upstream : https://github.com/LibreTranslate/LibreTranslate
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | l10n_plan | locale_check | locale_matrix

What OKTIMAS does with it: LibreTranslate — self-hosted machine translation API: l10n plan, locale check and locale matrix. AGPL-3.0: attribution only, upstream code is never copied.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9273, 'slug': 'LibreTranslate/LibreTranslate', 'name': 'LibreTranslate', 'license': 'AGPL-3.0', 'domain': 'i18n', 'summary': 'LibreTranslate — self-hosted machine translation API: l10n plan, locale check and locale matrix. AGPL-3.0: attribution only, upstream code is never copied.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_libretranslate_libretranslate_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def libretranslate_libretranslate_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def libretranslate_libretranslate_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def libretranslate_libretranslate_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def libretranslate_libretranslate_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_libretranslate_libretranslate_available",
    "libretranslate_libretranslate_get_info",
    "libretranslate_libretranslate_memory_add",
    "libretranslate_libretranslate_memory_search",
    "libretranslate_libretranslate_run",
]
