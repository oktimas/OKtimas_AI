"""FlashMLA integration for OKTIMAS (264/550) — inference-serving.

Upstream : https://github.com/deepseek-ai/FlashMLA
License  : MIT
Tier     : native-offline
Ops      : demo | roofline | kv_plan | gemm_tiles | capacity | quant_plan | config_review

What OKTIMAS does with it: FlashMLA (deepseek-ai) — inference-serving integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 264, 'slug': 'deepseek-ai/FlashMLA', 'name': 'FlashMLA', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'FlashMLA (deepseek-ai) — inference-serving integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['roofline', 'kv_plan', 'gemm_tiles'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_deepseek_ai_flashmla_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deepseek_ai_flashmla_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deepseek_ai_flashmla_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deepseek_ai_flashmla_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deepseek_ai_flashmla_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_deepseek_ai_flashmla_available",
    "deepseek_ai_flashmla_get_info",
    "deepseek_ai_flashmla_memory_add",
    "deepseek_ai_flashmla_memory_search",
    "deepseek_ai_flashmla_run",
]
