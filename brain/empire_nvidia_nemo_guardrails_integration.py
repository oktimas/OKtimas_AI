"""NeMo-Guardrails integration for OKTIMAS (219) — adversarial-ml.

Upstream : https://github.com/NVIDIA/NeMo-Guardrails
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | attack_plan | robustness_check | model_scan_plan

What OKTIMAS does with it: NeMo-Guardrails (NVIDIA) — attack plans, robustness checks and model-scan planning.

House implementation only.  The op algorithms are written from the upstream
README / paper / public API contract in the shared impl modules; no upstream
source is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'NVIDIA/NeMo-Guardrails', 'name': 'NeMo-Guardrails', 'license': 'Apache-2.0', 'domain': 'adversarial-ml', 'summary': 'NeMo-Guardrails (NVIDIA) — attack plans, robustness checks and model-scan planning.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache-2.0 (metadata from LICENSE)', 'license_source': 'repo_cards:metadata', 'link_status': 'metadata-only', 'user_num': 219, 'list_id': '1000', 'source': 'user-list-2026-12-16', 'flag': '', 'num': 7739, 'url': 'https://github.com/NVIDIA/NeMo-Guardrails'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_nvidia_nemo_guardrails_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nvidia_nemo_guardrails_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nvidia_nemo_guardrails_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nvidia_nemo_guardrails_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nvidia_nemo_guardrails_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nvidia_nemo_guardrails_available",
    "nvidia_nemo_guardrails_get_info",
    "nvidia_nemo_guardrails_memory_add",
    "nvidia_nemo_guardrails_memory_search",
    "nvidia_nemo_guardrails_run",
]
