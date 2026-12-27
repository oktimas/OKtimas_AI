"""Nunjucks integration for OKTIMAS (1542/550) — templating.

Upstream : https://github.com/mozilla/nunjucks
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | template_plan | template_safety_audit | scaffold_plan

What OKTIMAS does with it: Jinja-like templating for JavaScript with async support.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1542, 'slug': 'mozilla/nunjucks', 'name': 'Nunjucks', 'license': 'BSD-2-Clause', 'domain': 'templating', 'summary': 'Jinja-like templating for JavaScript with async support.', 'extra_ops': ['template_plan', 'template_safety_audit'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE)'}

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


def is_mozilla_nunjucks_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mozilla_nunjucks_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mozilla_nunjucks_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mozilla_nunjucks_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mozilla_nunjucks_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mozilla_nunjucks_available",
    "mozilla_nunjucks_get_info",
    "mozilla_nunjucks_memory_add",
    "mozilla_nunjucks_memory_search",
    "mozilla_nunjucks_run",
]
