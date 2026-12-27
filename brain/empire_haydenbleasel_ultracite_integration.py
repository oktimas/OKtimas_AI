"""ultracite integration for OKTIMAS (57/463) — code-quality.

Upstream : https://github.com/haydenbleasel/ultracite
License  : MIT (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | lint_plan | format_plan | complexity | dead_code | sast_scan | rule_map | type_review | taint_plan | import_order | prose_lint | spell_scan

What OKTIMAS does with it: ultracite (haydenbleasel) — lint/type plan, rule coverage check and CI budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9836, 'slug': 'haydenbleasel/ultracite', 'name': 'ultracite', 'license': 'MIT', 'domain': 'code-quality', 'summary': 'ultracite (haydenbleasel) — lint/type plan, rule coverage check and CI budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 57, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/haydenbleasel/ultracite'}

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
    "license_source": SPEC.get("license_source", "none"),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_haydenbleasel_ultracite_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def haydenbleasel_ultracite_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def haydenbleasel_ultracite_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def haydenbleasel_ultracite_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def haydenbleasel_ultracite_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_haydenbleasel_ultracite_available",
    "haydenbleasel_ultracite_get_info",
    "haydenbleasel_ultracite_memory_add",
    "haydenbleasel_ultracite_memory_search",
    "haydenbleasel_ultracite_run",
]
