"""Zoo Code integration for OKTIMAS (104 · Zoo-Code-Org/Zoo-Code) — editor-ide.

Upstream : https://github.com/Zoo-Code-Org/Zoo-Code
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | editor_plan | editor_plugin_check | editor_budget

What OKTIMAS does with it: Zoo Code gives you a whole dev team of AI agents in your code editor. — editor plans, plugin checks and budgets.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Zoo-Code-Org/Zoo-Code', 'name': 'Zoo Code', 'license': 'Apache-2.0', 'domain': 'editor-ide', 'summary': 'Zoo Code gives you a whole dev team of AI agents in your code editor. — editor plans, plugin checks and budgets.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 104, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Zoo-Code-Org/Zoo-Code', 'stars': 2198, 'language': 'TypeScript', 'size_kb': 243422, 'default_branch': 'main', 'pushed_at': '2026-12-20T09:41:44Z', 'archived': False, 'w2': True, 'num': 10445}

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


def is_zoo_code_org_zoo_code_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zoo_code_org_zoo_code_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zoo_code_org_zoo_code_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zoo_code_org_zoo_code_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zoo_code_org_zoo_code_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_zoo_code_org_zoo_code_available", "zoo_code_org_zoo_code_get_info",
    "zoo_code_org_zoo_code_memory_add", "zoo_code_org_zoo_code_memory_search", "zoo_code_org_zoo_code_run",
]
