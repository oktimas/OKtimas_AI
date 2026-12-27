"""AI DL ML Tutorials integration for OKTIMAS (2930/550) — learning-corpus.

Upstream : https://github.com/TarrySingh/Artificial-Intelligence-Deep-Learning-Machine-Learning-Tutorials
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | study_plan | curriculum_map | corpus_audit | exercise_plan

What OKTIMAS does with it: Free hands-on AI courses that run on Colab, Kaggle, Binder, Codespaces and Jupyter.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2930, 'slug': 'TarrySingh/Artificial-Intelligence-Deep-Learning-Machine-Learning-Tutorials', 'name': 'AI DL ML Tutorials', 'license': 'NOASSERTION', 'domain': 'learning-corpus', 'summary': 'Free hands-on AI courses that run on Colab, Kaggle, Binder, Codespaces and Jupyter.', 'extra_ops': ['study_plan'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_tarrysingh_artificial_intelligence_deep_learning_machine_lea_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def tarrysingh_artificial_intelligence_deep_learning_machine_lea_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def tarrysingh_artificial_intelligence_deep_learning_machine_lea_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def tarrysingh_artificial_intelligence_deep_learning_machine_lea_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def tarrysingh_artificial_intelligence_deep_learning_machine_lea_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_tarrysingh_artificial_intelligence_deep_learning_machine_lea_available",
    "tarrysingh_artificial_intelligence_deep_learning_machine_lea_get_info",
    "tarrysingh_artificial_intelligence_deep_learning_machine_lea_memory_add",
    "tarrysingh_artificial_intelligence_deep_learning_machine_lea_memory_search",
    "tarrysingh_artificial_intelligence_deep_learning_machine_lea_run",
]
