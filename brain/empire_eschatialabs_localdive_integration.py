"""Localdive integration for OKTIMAS (6603/550) — model-family.

Upstream : https://github.com/EschatiaLabs/localdive
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: The #1 fully local, free and open source alternative to OpenAI Skydive. Talk to your computer and it does the task: localdive listens, answers, points and clicks with local models on macOS, Windows and Linux. Install with npm, npx…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6603, 'slug': 'EschatiaLabs/localdive', 'name': 'Localdive', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'The #1 fully local, free and open source alternative to OpenAI Skydive. Talk to your computer and it does the task: localdive listens, answers, points and clicks with local models on macOS, Windows and Linux. Install with npm, npx…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_eschatialabs_localdive_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def eschatialabs_localdive_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def eschatialabs_localdive_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def eschatialabs_localdive_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def eschatialabs_localdive_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_eschatialabs_localdive_available",
    "eschatialabs_localdive_get_info",
    "eschatialabs_localdive_memory_add",
    "eschatialabs_localdive_memory_search",
    "eschatialabs_localdive_run",
]
