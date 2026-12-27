"""every-programmer-should-know integration for OKTIMAS (7985/550) — learning-corpus.

Upstream : https://github.com/mtdvio/every-programmer-should-know
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | curriculum_map | study_plan | corpus_audit | exercise_plan

What OKTIMAS does with it: every-programmer-should-know (mtdvio) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7985, 'slug': 'mtdvio/every-programmer-should-know', 'name': 'every-programmer-should-know', 'license': 'CC-BY-4.0', 'domain': 'learning-corpus', 'summary': "every-programmer-should-know (mtdvio) — curriculum map, study plan, corpus audit and exercise ladder over the repo's own structure.", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC-BY-4.0 (read from LICENSE)'}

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


def is_mtdvio_every_programmer_should_know_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mtdvio_every_programmer_should_know_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mtdvio_every_programmer_should_know_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mtdvio_every_programmer_should_know_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mtdvio_every_programmer_should_know_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mtdvio_every_programmer_should_know_available",
    "mtdvio_every_programmer_should_know_get_info",
    "mtdvio_every_programmer_should_know_memory_add",
    "mtdvio_every_programmer_should_know_memory_search",
    "mtdvio_every_programmer_should_know_run",
]
