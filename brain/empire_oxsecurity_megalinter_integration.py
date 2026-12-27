"""megalinter integration for OKTIMAS (6413/550) — cicd-pipeline.

Upstream : https://github.com/oxsecurity/megalinter
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | pipeline_plan | runner_matrix | gate_policy

What OKTIMAS does with it: megalinter (oxsecurity) — workflow plan, job/step graph check and runner-minute budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6413, 'slug': 'oxsecurity/megalinter', 'name': 'megalinter', 'license': 'AGPL-3.0', 'domain': 'cicd-pipeline', 'summary': 'megalinter (oxsecurity) — workflow plan, job/step graph check and runner-minute budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_oxsecurity_megalinter_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def oxsecurity_megalinter_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def oxsecurity_megalinter_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def oxsecurity_megalinter_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def oxsecurity_megalinter_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_oxsecurity_megalinter_available",
    "oxsecurity_megalinter_get_info",
    "oxsecurity_megalinter_memory_add",
    "oxsecurity_megalinter_memory_search",
    "oxsecurity_megalinter_run",
]
