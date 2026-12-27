"""streaming-llm integration for OKTIMAS (251/550) — rl-environment.

Upstream : https://github.com/mit-han-lab/streaming-llm
License  : MIT
Tier     : native-offline
Ops      : demo | kv_plan | long_context_probe | kv_evict | episode_stats | compare | rollout

What OKTIMAS does with it: streaming-llm (mit-han-lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 251, 'slug': 'mit-han-lab/streaming-llm', 'name': 'streaming-llm', 'license': 'MIT', 'domain': 'rl-environment', 'summary': 'streaming-llm (mit-han-lab) — rl-environment integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['kv_plan', 'long_context_probe', 'kv_evict'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_mit_han_lab_streaming_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mit_han_lab_streaming_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mit_han_lab_streaming_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mit_han_lab_streaming_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mit_han_lab_streaming_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mit_han_lab_streaming_llm_available",
    "mit_han_lab_streaming_llm_get_info",
    "mit_han_lab_streaming_llm_memory_add",
    "mit_han_lab_streaming_llm_memory_search",
    "mit_han_lab_streaming_llm_run",
]
