"""RuoCun integration for OKTIMAS (6918/550) — agent-architecture.

Upstream : https://github.com/hmmgotit/RuoCun
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 若存是一套 Python 终端 Coding Agent。Terminal-Bench 2.1 项目自测通过 71 / 89 项任务（79.78%）。与官方榜的 Codex + GPT‑6 Astra（xhigh，85.8%）相差约 6 个百分点，按 89 题折算约 5 题。89 题已确认输入 token 的缓存命中率为 99.22%。测评口径见 README。 CL-Bench 派生 19 题项目自测中，若存 v2.6.0 全部通过、累计 15.700 分，DSH…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6918, 'slug': 'hmmgotit/RuoCun', 'name': 'RuoCun', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': '若存是一套 Python 终端 Coding Agent。Terminal-Bench 2.1 项目自测通过 71 / 89 项任务（79.78%）。与官方榜的 Codex + GPT‑6 Astra（xhigh，85.8%）相差约 6 个百分点，按 89 题折算约 5 题。89 题已确认输入 token 的缓存命中率为 99.22%。测评口径见 README。 CL-Bench 派生 19 题项目自测中，若存 v2.6.0 全部通过、累计 15.700 分，DSH…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_hmmgotit_ruocun_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hmmgotit_ruocun_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hmmgotit_ruocun_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hmmgotit_ruocun_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hmmgotit_ruocun_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hmmgotit_ruocun_available",
    "hmmgotit_ruocun_get_info",
    "hmmgotit_ruocun_memory_add",
    "hmmgotit_ruocun_memory_search",
    "hmmgotit_ruocun_run",
]
