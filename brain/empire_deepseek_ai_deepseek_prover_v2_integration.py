"""DeepSeek-Prover-V2 integration for OKTIMAS (161/550) — model-family.

Upstream : https://github.com/deepseek-ai/DeepSeek-Prover-V2
License  : unverified
Tier     : native-offline
Ops      : demo | proof_state | param_count | context_budget | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: DeepSeek-Prover-V2 (deepseek-ai) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 161, 'slug': 'deepseek-ai/DeepSeek-Prover-V2', 'name': 'DeepSeek-Prover-V2', 'license': 'unverified', 'domain': 'model-family', 'summary': 'DeepSeek-Prover-V2 (deepseek-ai) — model-family integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['proof_state', 'param_count', 'context_budget'], 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_deepseek_ai_deepseek_prover_v2_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deepseek_ai_deepseek_prover_v2_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deepseek_ai_deepseek_prover_v2_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deepseek_ai_deepseek_prover_v2_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deepseek_ai_deepseek_prover_v2_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_deepseek_ai_deepseek_prover_v2_available",
    "deepseek_ai_deepseek_prover_v2_get_info",
    "deepseek_ai_deepseek_prover_v2_memory_add",
    "deepseek_ai_deepseek_prover_v2_memory_search",
    "deepseek_ai_deepseek_prover_v2_run",
]
