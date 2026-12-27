"""Pi Web Access integration for OKTIMAS (325 · nicobailon/pi-web-access) — web-search.

Upstream : https://github.com/nicobailon/pi-web-access
License  : MIT
Tier     : native-offline
Ops      : demo | search_plan | result_normalize | answer_citations

What OKTIMAS does with it: Web search and content extraction extension for Pi coding agent — search plans, result normalisation and citation checks.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'nicobailon/pi-web-access', 'name': 'Pi Web Access', 'license': 'MIT', 'domain': 'web-search', 'summary': 'Web search and content extraction extension for Pi coding agent — search plans, result normalisation and citation checks.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 325, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/nicobailon/pi-web-access', 'stars': 1927, 'language': 'JavaScript', 'size_kb': 11821, 'default_branch': 'main', 'pushed_at': '2026-12-17T00:54:11Z', 'archived': False, 'w2': True, 'num': 10651}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_nicobailon_pi_web_access_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nicobailon_pi_web_access_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nicobailon_pi_web_access_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nicobailon_pi_web_access_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nicobailon_pi_web_access_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_nicobailon_pi_web_access_available", "nicobailon_pi_web_access_get_info",
    "nicobailon_pi_web_access_memory_add", "nicobailon_pi_web_access_memory_search", "nicobailon_pi_web_access_run",
]
