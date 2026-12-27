"""AutoDAN Turbo integration for OKTIMAS (3958/550) — peft-quantization.

Upstream : https://github.com/SaFo-Lab/AutoDAN-Turbo
License  : MIT
Tier     : native-offline
Ops      : demo | lora_plan | quant_plan | config_review

What OKTIMAS does with it: [ICLR 2025 Spotlight] The official implementation of our ICLR2025 paper "AutoDAN-Turbo: A Lifelong Agent for Strategy Self-Exploration to Jailbreak LLMs".

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3958, 'slug': 'SaFo-Lab/AutoDAN-Turbo', 'name': 'AutoDAN Turbo', 'license': 'MIT', 'domain': 'peft-quantization', 'summary': '[ICLR 2025 Spotlight] The official implementation of our ICLR2025 paper "AutoDAN-Turbo: A Lifelong Agent for Strategy Self-Exploration to Jailbreak LLMs".', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_safo_lab_autodan_turbo_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def safo_lab_autodan_turbo_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def safo_lab_autodan_turbo_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def safo_lab_autodan_turbo_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def safo_lab_autodan_turbo_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_safo_lab_autodan_turbo_available",
    "safo_lab_autodan_turbo_get_info",
    "safo_lab_autodan_turbo_memory_add",
    "safo_lab_autodan_turbo_memory_search",
    "safo_lab_autodan_turbo_run",
]
