"""qlora integration for OKTIMAS (218/550) — training-systems.

Upstream : https://github.com/artidoro/qlora
License  : MIT
Tier     : native-offline
Ops      : demo | adapter_merge | lora_plan | quant_plan | config_review | train_plan | parallel_plan

What OKTIMAS does with it: qlora (artidoro) — training-systems integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 218, 'slug': 'artidoro/qlora', 'name': 'qlora', 'license': 'MIT', 'domain': 'training-systems', 'summary': 'qlora (artidoro) — training-systems integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['adapter_merge', 'lora_plan', 'quant_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_artidoro_qlora_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def artidoro_qlora_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def artidoro_qlora_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def artidoro_qlora_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def artidoro_qlora_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_artidoro_qlora_available",
    "artidoro_qlora_get_info",
    "artidoro_qlora_memory_add",
    "artidoro_qlora_memory_search",
    "artidoro_qlora_run",
]
