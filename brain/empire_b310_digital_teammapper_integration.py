"""TeamMapper integration for OKTIMAS (2276/550) — diagramming.

Upstream : https://github.com/b310-digital/teammapper
License  : MIT
Tier     : native-offline
Ops      : demo | diagram_plan | diagram_syntax_check | diagram_budget

What OKTIMAS does with it: Collaborative mind-mapping web app.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2276, 'slug': 'b310-digital/teammapper', 'name': 'TeamMapper', 'license': 'MIT', 'domain': 'diagramming', 'summary': 'Collaborative mind-mapping web app.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_b310_digital_teammapper_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def b310_digital_teammapper_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def b310_digital_teammapper_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def b310_digital_teammapper_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def b310_digital_teammapper_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_b310_digital_teammapper_available",
    "b310_digital_teammapper_get_info",
    "b310_digital_teammapper_memory_add",
    "b310_digital_teammapper_memory_search",
    "b310_digital_teammapper_run",
]
