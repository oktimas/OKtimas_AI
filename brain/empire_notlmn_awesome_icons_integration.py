"""awesome-icons integration for OKTIMAS (8619/550) — learning-corpus.

Upstream : https://github.com/notlmn/awesome-icons
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: awesome-icons (notlmn) — index plan, link/licence check and topic-coverage matrix.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 8619, 'slug': 'notlmn/awesome-icons', 'name': 'awesome-icons', 'license': 'CC0-1.0', 'domain': 'learning-corpus', 'summary': 'awesome-icons (notlmn) — index plan, link/licence check and topic-coverage matrix.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from license)'}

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


def is_notlmn_awesome_icons_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def notlmn_awesome_icons_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def notlmn_awesome_icons_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def notlmn_awesome_icons_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def notlmn_awesome_icons_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_notlmn_awesome_icons_available",
    "notlmn_awesome_icons_get_info",
    "notlmn_awesome_icons_memory_add",
    "notlmn_awesome_icons_memory_search",
    "notlmn_awesome_icons_run",
]
