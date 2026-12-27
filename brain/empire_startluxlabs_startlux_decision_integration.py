"""StartLux Decision integration for OKTIMAS (381 · StartLuxLabs/StartLux-Decision) — model-family.

Upstream : https://github.com/StartLuxLabs/StartLux-Decision
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Open decision models from 0.8B to 27B: a calibrated probability for every option in one pass, and a short thought only when unsure. Engine for vLLM, llama.cpp and MLX. — model cards, config review and quant plans.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'StartLuxLabs/StartLux-Decision', 'name': 'StartLux Decision', 'license': 'Apache-2.0', 'domain': 'model-family', 'summary': 'Open decision models from 0.8B to 27B: a calibrated probability for every option in one pass, and a short thought only when unsure. Engine for vLLM, llama.cpp and MLX. — model cards, config review and quant plans.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'Apache License 2.0', 'link_status': 'ok', 'user_num': 381, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/StartLuxLabs/StartLux-Decision', 'stars': 1815, 'language': 'Python', 'size_kb': 116022, 'default_branch': 'main', 'pushed_at': '2026-12-18T05:43:54Z', 'archived': False, 'w2': True, 'num': 10705}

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
    "stars": SPEC.get("stars", 0),
    "language": SPEC.get("language", ""),
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_startluxlabs_startlux_decision_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def startluxlabs_startlux_decision_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def startluxlabs_startlux_decision_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def startluxlabs_startlux_decision_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def startluxlabs_startlux_decision_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_startluxlabs_startlux_decision_available", "startluxlabs_startlux_decision_get_info",
    "startluxlabs_startlux_decision_memory_add", "startluxlabs_startlux_decision_memory_search", "startluxlabs_startlux_decision_run",
]
