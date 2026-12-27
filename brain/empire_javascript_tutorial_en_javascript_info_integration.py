"""en.javascript.info integration for OKTIMAS (8018/550) — learning-corpus.

Upstream : https://github.com/javascript-tutorial/en.javascript.info
License  : unverified
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: en.javascript.info (javascript-tutorial) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8018, 'slug': 'javascript-tutorial/en.javascript.info', 'name': 'en.javascript.info', 'license': 'unverified', 'domain': 'learning-corpus', 'summary': "en.javascript.info (javascript-tutorial) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.", 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_javascript_tutorial_en_javascript_info_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def javascript_tutorial_en_javascript_info_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def javascript_tutorial_en_javascript_info_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def javascript_tutorial_en_javascript_info_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def javascript_tutorial_en_javascript_info_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_javascript_tutorial_en_javascript_info_available",
    "javascript_tutorial_en_javascript_info_get_info",
    "javascript_tutorial_en_javascript_info_memory_add",
    "javascript_tutorial_en_javascript_info_memory_search",
    "javascript_tutorial_en_javascript_info_run",
]
