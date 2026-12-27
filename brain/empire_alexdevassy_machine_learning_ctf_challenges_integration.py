"""Machine Learning CTF Challenges integration for OKTIMAS (9697/550) — benchmark.

Upstream : https://github.com/alexdevassy/Machine_Learning_CTF_Challenges
License  : unverified
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Hack AI/ML applications — CTF challenges for model attacks, LLMs and AI Agent exploitation.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9697, 'slug': 'alexdevassy/Machine_Learning_CTF_Challenges', 'name': 'Machine Learning CTF Challenges', 'license': 'unverified', 'domain': 'benchmark', 'summary': 'Hack AI/ML applications — CTF challenges for model attacks, LLMs and AI Agent exploitation.', 'link_status': 'ok', 'license_verified': False, 'license_detail': ''}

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


def is_alexdevassy_machine_learning_ctf_challenges_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alexdevassy_machine_learning_ctf_challenges_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alexdevassy_machine_learning_ctf_challenges_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alexdevassy_machine_learning_ctf_challenges_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alexdevassy_machine_learning_ctf_challenges_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alexdevassy_machine_learning_ctf_challenges_available",
    "alexdevassy_machine_learning_ctf_challenges_get_info",
    "alexdevassy_machine_learning_ctf_challenges_memory_add",
    "alexdevassy_machine_learning_ctf_challenges_memory_search",
    "alexdevassy_machine_learning_ctf_challenges_run",
]
