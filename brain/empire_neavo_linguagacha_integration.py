"""LinguaGacha integration for OKTIMAS (134/463) — translation-speech.

Upstream : https://github.com/neavo/LinguaGacha
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | asr_plan | model_quality_check | inference_budget

What OKTIMAS does with it: LinguaGacha (neavo) — translation plan, language/quality check and token budget.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared impl module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9909, 'slug': 'neavo/LinguaGacha', 'name': 'LinguaGacha', 'license': 'NOASSERTION', 'domain': 'translation-speech', 'summary': 'LinguaGacha (neavo) — translation plan, language/quality check and token budget.', 'extra_ops': [], 'link_status': 'ok', 'license_verified': False, 'license_source': 'api-metadata', 'license_detail': '', 'user_num': 134, 'list_id': '650n', 'source': 'user list 650n (2026-12-19)', 'flag': '', 'resolution': 'direct', 'url': 'https://github.com/neavo/LinguaGacha'}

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


def is_neavo_linguagacha_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def neavo_linguagacha_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def neavo_linguagacha_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def neavo_linguagacha_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def neavo_linguagacha_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_neavo_linguagacha_available",
    "neavo_linguagacha_get_info",
    "neavo_linguagacha_memory_add",
    "neavo_linguagacha_memory_search",
    "neavo_linguagacha_run",
]
