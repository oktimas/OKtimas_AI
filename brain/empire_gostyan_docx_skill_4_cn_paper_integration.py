"""Docx Skill 4 Cn Paper integration for OKTIMAS (12325/550) — prompt-optimization.

Upstream : https://github.com/Gostyan/docx-skill-4-cn-paper
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 中文论文常用排版格式Skills，适用于课程论文、数模竞赛、毕业论文等场景，让llm agent写word论文或者将.md转.docx时可调用.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12325, 'slug': 'Gostyan/docx-skill-4-cn-paper', 'name': 'Docx Skill 4 Cn Paper', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '中文论文常用排版格式Skills，适用于课程论文、数模竞赛、毕业论文等场景，让llm agent写word论文或者将.md转.docx时可调用.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_gostyan_docx_skill_4_cn_paper_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gostyan_docx_skill_4_cn_paper_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gostyan_docx_skill_4_cn_paper_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gostyan_docx_skill_4_cn_paper_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gostyan_docx_skill_4_cn_paper_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gostyan_docx_skill_4_cn_paper_available",
    "gostyan_docx_skill_4_cn_paper_get_info",
    "gostyan_docx_skill_4_cn_paper_memory_add",
    "gostyan_docx_skill_4_cn_paper_memory_search",
    "gostyan_docx_skill_4_cn_paper_run",
]
