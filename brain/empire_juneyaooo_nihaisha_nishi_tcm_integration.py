"""Nihaisha Nishi Tcm integration for OKTIMAS (5 · JuneYaooo/nihaisha-nishi-tcm) — agent-skills.

Upstream : https://github.com/JuneYaooo/nihaisha-nishi-tcm
License  : unverified (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | skill_plan | skill_manifest_check | skill_token_budget | skill_matrix

What OKTIMAS does with it: 倪海厦中医课程资料的 Agent Skill：支持课程检索、方证穴位辨析、学习笔记整理与板书截图证据索引。 | An Agent Skill for Ni Haisha TCM course study, formula-pattern lookup, acupoint reference, and screenshot evidence indexing. — agent-skill manifest checks, trigger planning and context budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'JuneYaooo/nihaisha-nishi-tcm', 'name': 'Nihaisha Nishi Tcm', 'license': 'unverified', 'domain': 'agent-skills', 'summary': '倪海厦中医课程资料的 Agent Skill：支持课程检索、方证穴位辨析、学习笔记整理与板书截图证据索引。 | An Agent Skill for Ni Haisha TCM course study, formula-pattern lookup, acupoint reference, and screenshot evidence indexing. — agent-skill manifest checks, trigger planning and context budget.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'no licence metadata and no LICENSE file', 'link_status': 'unknown', 'user_num': 5, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/JuneYaooo/nihaisha-nishi-tcm', 'stars': 2339, 'language': 'Python', 'size_kb': 96848, 'default_branch': 'main', 'pushed_at': '2026-12-16T03:26:20Z', 'archived': False, 'w2': True, 'num': 10356}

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


def is_juneyaooo_nihaisha_nishi_tcm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def juneyaooo_nihaisha_nishi_tcm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def juneyaooo_nihaisha_nishi_tcm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def juneyaooo_nihaisha_nishi_tcm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def juneyaooo_nihaisha_nishi_tcm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_juneyaooo_nihaisha_nishi_tcm_available", "juneyaooo_nihaisha_nishi_tcm_get_info",
    "juneyaooo_nihaisha_nishi_tcm_memory_add", "juneyaooo_nihaisha_nishi_tcm_memory_search", "juneyaooo_nihaisha_nishi_tcm_run",
]
