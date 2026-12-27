"""china-dictatorship integration for OKTIMAS (58/463) — learning-corpus.

Upstream : https://github.com/cirosantilli/china-dictatorship
License  : CC-BY-SA-4.0 (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: china-dictatorship (cirosantilli) — index plan, link/licence check and topic-coverage matrix.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9837, 'slug': 'cirosantilli/china-dictatorship', 'name': 'china-dictatorship', 'license': 'CC-BY-SA-4.0', 'domain': 'learning-corpus', 'summary': 'china-dictatorship (cirosantilli) — index plan, link/licence check and topic-coverage matrix.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 58, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/cirosantilli/china-dictatorship'}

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


def is_cirosantilli_china_dictatorship_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cirosantilli_china_dictatorship_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cirosantilli_china_dictatorship_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cirosantilli_china_dictatorship_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cirosantilli_china_dictatorship_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cirosantilli_china_dictatorship_available",
    "cirosantilli_china_dictatorship_get_info",
    "cirosantilli_china_dictatorship_memory_add",
    "cirosantilli_china_dictatorship_memory_search",
    "cirosantilli_china_dictatorship_run",
]
