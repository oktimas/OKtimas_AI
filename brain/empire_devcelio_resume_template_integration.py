"""Resume Template integration for OKTIMAS (406 · devcelio/resume-template) — agent-skills.

Upstream : https://github.com/devcelio/resume-template
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: Agent skills plugin to write, tailor and compile ATS-friendly LaTeX resumes. — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'devcelio/resume-template', 'name': 'Resume Template', 'license': 'Apache-2.0', 'domain': 'agent-skills', 'summary': 'Agent skills plugin to write, tailor and compile ATS-friendly LaTeX resumes. — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 406, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/devcelio/resume-template', 'stars': 1809, 'language': 'TeX', 'size_kb': 194, 'default_branch': 'main', 'pushed_at': '2026-12-08T18:01:56Z', 'archived': False, 'w2': True, 'num': 10729}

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


def is_devcelio_resume_template_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def devcelio_resume_template_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def devcelio_resume_template_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def devcelio_resume_template_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def devcelio_resume_template_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_devcelio_resume_template_available", "devcelio_resume_template_get_info",
    "devcelio_resume_template_memory_add", "devcelio_resume_template_memory_search", "devcelio_resume_template_run",
]
