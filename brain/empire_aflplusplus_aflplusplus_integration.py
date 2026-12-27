"""AFL++ integration for OKTIMAS (988/550) — fuzzing.

Upstream : https://github.com/AFLplusplus/AFLplusplus
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | fuzz_plan | corpus_plan | crash_triage

What OKTIMAS does with it: Coverage-guided fuzzer for native code (AFL++).

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 988, 'slug': 'AFLplusplus/AFLplusplus', 'name': 'AFL++', 'license': 'AGPL-3.0', 'domain': 'fuzzing', 'summary': 'Coverage-guided fuzzer for native code (AFL++).', 'extra_ops': ['fuzz_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'AGPL-3.0 (read from LICENSE)'}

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


def is_aflplusplus_aflplusplus_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aflplusplus_aflplusplus_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aflplusplus_aflplusplus_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aflplusplus_aflplusplus_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aflplusplus_aflplusplus_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aflplusplus_aflplusplus_available",
    "aflplusplus_aflplusplus_get_info",
    "aflplusplus_aflplusplus_memory_add",
    "aflplusplus_aflplusplus_memory_search",
    "aflplusplus_aflplusplus_run",
]
