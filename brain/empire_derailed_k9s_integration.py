"""k9s integration for OKTIMAS (3077/550) — self-hosting.

Upstream : https://github.com/derailed/k9s
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | deploy_plan | service_catalog | rollback_plan

What OKTIMAS does with it: k9s terminal Kubernetes UI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3077, 'slug': 'derailed/k9s', 'name': 'k9s', 'license': 'Apache-2.0', 'domain': 'self-hosting', 'summary': 'k9s terminal Kubernetes UI.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_derailed_k9s_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def derailed_k9s_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def derailed_k9s_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def derailed_k9s_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def derailed_k9s_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_derailed_k9s_available",
    "derailed_k9s_get_info",
    "derailed_k9s_memory_add",
    "derailed_k9s_memory_search",
    "derailed_k9s_run",
]
