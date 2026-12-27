"""cisco/mercury integration for OKTIMAS (9069/550) — network-ops.

Upstream : https://github.com/cisco/mercury
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | capture_plan | throughput_plan | path_analysis

What OKTIMAS does with it: mercury (cisco) — capture plans, path analysis and throughput budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9069, 'slug': 'cisco/mercury', 'name': 'cisco/mercury', 'license': 'BSD-3-Clause', 'domain': 'network-ops', 'summary': 'mercury (cisco) — capture plans, path analysis and throughput budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE)'}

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


def is_cisco_mercury_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cisco_mercury_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cisco_mercury_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cisco_mercury_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cisco_mercury_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cisco_mercury_available",
    "cisco_mercury_get_info",
    "cisco_mercury_memory_add",
    "cisco_mercury_memory_search",
    "cisco_mercury_run",
]
