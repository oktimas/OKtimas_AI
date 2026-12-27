"""text-dedup integration for OKTIMAS (5297/550) — text-analytics.

Upstream : https://github.com/ChenghaoMou/text-dedup
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | topic_plan | keyphrase_plan | sentiment_plan | dedup_plan | spell_plan | language_check

What OKTIMAS does with it: text-dedup (ChenghaoMou) — topic/keyphrase planning, sentiment coverage, dedup strategy and spellcheck budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5297, 'slug': 'ChenghaoMou/text-dedup', 'name': 'text-dedup', 'license': 'Apache-2.0', 'domain': 'text-analytics', 'summary': 'text-dedup (ChenghaoMou) — topic/keyphrase planning, sentiment coverage, dedup strategy and spellcheck budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_chenghaomou_text_dedup_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def chenghaomou_text_dedup_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def chenghaomou_text_dedup_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def chenghaomou_text_dedup_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def chenghaomou_text_dedup_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_chenghaomou_text_dedup_available",
    "chenghaomou_text_dedup_get_info",
    "chenghaomou_text_dedup_memory_add",
    "chenghaomou_text_dedup_memory_search",
    "chenghaomou_text_dedup_run",
]
