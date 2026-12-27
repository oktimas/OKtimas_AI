"""Introduction To Quantitative Finance integration for OKTIMAS (317 · Barca0412/Introduction-to-Quantitative-Finance) — learning-corpus.

Upstream : https://github.com/Barca0412/Introduction-to-Quantitative-Finance
License  : MIT
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: Open-source quant finance site by Hunan University FinTech Association, Quant Group: FinPaperRadar (daily AI-in-finance papers from arXiv, NBER and conferences), open-source quant tools,… — curriculum maps, study plans and corpus audits.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'Barca0412/Introduction-to-Quantitative-Finance', 'name': 'Introduction To Quantitative Finance', 'license': 'MIT', 'domain': 'learning-corpus', 'summary': 'Open-source quant finance site by Hunan University FinTech Association, Quant Group: FinPaperRadar (daily AI-in-finance papers from arXiv, NBER and conferences), open-source quant tools,… — curriculum maps, study plans and corpus audits.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 317, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/Barca0412/Introduction-to-Quantitative-Finance', 'stars': 1934, 'language': 'Python', 'size_kb': 2241124, 'default_branch': 'main', 'pushed_at': '2026-12-20T03:38:50Z', 'archived': False, 'w2': True, 'num': 10643}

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


def is_barca0412_introduction_to_quantitative_finance_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def barca0412_introduction_to_quantitative_finance_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def barca0412_introduction_to_quantitative_finance_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def barca0412_introduction_to_quantitative_finance_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def barca0412_introduction_to_quantitative_finance_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_barca0412_introduction_to_quantitative_finance_available", "barca0412_introduction_to_quantitative_finance_get_info",
    "barca0412_introduction_to_quantitative_finance_memory_add", "barca0412_introduction_to_quantitative_finance_memory_search", "barca0412_introduction_to_quantitative_finance_run",
]
