"""mlc-llm integration for OKTIMAS (238/550) — peft-quantization.

Upstream : https://github.com/mlc-ai/mlc-llm
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | quant_plan | capacity | lora_plan | config_review

What OKTIMAS does with it: mlc-llm (mlc-ai) — peft-quantization integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 238, 'slug': 'mlc-ai/mlc-llm', 'name': 'mlc-llm', 'license': 'Apache-2.0', 'domain': 'peft-quantization', 'summary': 'mlc-llm (mlc-ai) — peft-quantization integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['quant_plan', 'capacity'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_mlc_ai_mlc_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mlc_ai_mlc_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mlc_ai_mlc_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mlc_ai_mlc_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mlc_ai_mlc_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mlc_ai_mlc_llm_available",
    "mlc_ai_mlc_llm_get_info",
    "mlc_ai_mlc_llm_memory_add",
    "mlc_ai_mlc_llm_memory_search",
    "mlc_ai_mlc_llm_run",
]
