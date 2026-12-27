"""Llama2 Webui integration for OKTIMAS (310 · liltom-dev/llama2-webui) — inference-serving.

Upstream : https://github.com/liltom-dev/llama2-webui
License  : MIT
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Run any Llama 2 locally with gradio UI on GPU or CPU from anywhere (Linux/Windows/Mac). Use `llama2-wrapper` as your local llama2 backend for Generative Agents/Apps. — planning, validation and estimation over the public contract.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine modules; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'liltom-dev/llama2-webui', 'name': 'Llama2 Webui', 'license': 'MIT', 'domain': 'inference-serving', 'summary': 'Run any Llama 2 locally with gradio UI on GPU or CPU from anywhere (Linux/Windows/Mac). Use `llama2-wrapper` as your local llama2 backend for Generative Agents/Apps. — planning, validation and estimation over the public contract.', 'extra_ops': [], 'license_verified': True, 'license_detail': 'MIT License', 'link_status': 'ok', 'user_num': 310, 'list_id': '500d20', 'source': 'user list 500d20 (2026-12-19 pasted, 2026-12-20 verified)', 'flag': '', 'url': 'https://github.com/liltom-dev/llama2-webui', 'stars': 1927, 'language': 'Jupyter Notebook', 'size_kb': 1075, 'default_branch': 'main', 'pushed_at': '2024-03-22T09:50:24Z', 'archived': False, 'w2': True, 'num': 10636}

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


def is_liltom_dev_llama2_webui_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def liltom_dev_llama2_webui_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def liltom_dev_llama2_webui_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def liltom_dev_llama2_webui_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def liltom_dev_llama2_webui_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_liltom_dev_llama2_webui_available", "liltom_dev_llama2_webui_get_info",
    "liltom_dev_llama2_webui_memory_add", "liltom_dev_llama2_webui_memory_search", "liltom_dev_llama2_webui_run",
]
