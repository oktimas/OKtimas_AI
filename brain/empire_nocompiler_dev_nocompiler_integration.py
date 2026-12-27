"""NoCompiler integration for OKTIMAS (6493/550) — memory.

Upstream : https://github.com/nocompiler-dev/NoCompiler
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: Not Only Compiler. Let AI agents directly optimize compiled binaries, with correctness proved in Lean 4.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6493, 'slug': 'nocompiler-dev/NoCompiler', 'name': 'NoCompiler', 'license': 'Apache-2.0', 'domain': 'memory', 'summary': 'Not Only Compiler. Let AI agents directly optimize compiled binaries, with correctness proved in Lean 4.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_nocompiler_dev_nocompiler_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nocompiler_dev_nocompiler_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nocompiler_dev_nocompiler_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nocompiler_dev_nocompiler_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nocompiler_dev_nocompiler_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nocompiler_dev_nocompiler_available",
    "nocompiler_dev_nocompiler_get_info",
    "nocompiler_dev_nocompiler_memory_add",
    "nocompiler_dev_nocompiler_memory_search",
    "nocompiler_dev_nocompiler_run",
]
