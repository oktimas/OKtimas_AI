"""Pmetal integration for OKTIMAS (10657/550) — post-training-rl.

Upstream : https://github.com/Epistates/pmetal
License  : NOASSERTION
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Apple Silicon ML framework in Rust for LLM, VLM, speech, and image inference, fine-tuning (LoRA/QLoRA/DoRA, GRPO, DPO, distillation), and serving on MLX, Metal, and ANE—with NVFP4/GGUF quantization, SSD MoE/PLE streaming, multi-Mac RDMA…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10657, 'slug': 'Epistates/pmetal', 'name': 'Pmetal', 'license': 'NOASSERTION', 'domain': 'post-training-rl', 'summary': 'Apple Silicon ML framework in Rust for LLM, VLM, speech, and image inference, fine-tuning (LoRA/QLoRA/DoRA, GRPO, DPO, distillation), and serving on MLX, Metal, and ANE—with NVFP4/GGUF quantization, SSD MoE/PLE streaming, multi-Mac RDMA…', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'Other'}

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


def is_epistates_pmetal_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def epistates_pmetal_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def epistates_pmetal_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def epistates_pmetal_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def epistates_pmetal_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_epistates_pmetal_available",
    "epistates_pmetal_get_info",
    "epistates_pmetal_memory_add",
    "epistates_pmetal_memory_search",
    "epistates_pmetal_run",
]
