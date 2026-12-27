"""BenchmarkJava integration for OKTIMAS (6785/550) — security-ops.

Upstream : https://github.com/OWASP-Benchmark/BenchmarkJava
License  : GPL-2.0
Tier     : native-offline
Ops      : demo | ioc_extract | engagement_plan | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: BenchmarkJava (OWASP-Benchmark) — control plan, coverage check and test/exploit budget.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6785, 'slug': 'OWASP-Benchmark/BenchmarkJava', 'name': 'BenchmarkJava', 'license': 'GPL-2.0', 'domain': 'security-ops', 'summary': 'BenchmarkJava (OWASP-Benchmark) — control plan, coverage check and test/exploit budget.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-2.0 (read from LICENSE)'}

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


def is_owasp_benchmark_benchmarkjava_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def owasp_benchmark_benchmarkjava_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def owasp_benchmark_benchmarkjava_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def owasp_benchmark_benchmarkjava_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def owasp_benchmark_benchmarkjava_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_owasp_benchmark_benchmarkjava_available",
    "owasp_benchmark_benchmarkjava_get_info",
    "owasp_benchmark_benchmarkjava_memory_add",
    "owasp_benchmark_benchmarkjava_memory_search",
    "owasp_benchmark_benchmarkjava_run",
]
