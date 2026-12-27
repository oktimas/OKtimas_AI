"""DeepSeek Harness Linux integration for OKTIMAS (5792/550) — model-family.

Upstream : https://github.com/Zhou-Yujing114514/deepseek-harness-linux
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: First-class Linux packaging for DeepSeek Harness desktop — AppImage, .deb, .tar.gz for x64/arm64, built by native CI.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5792, 'slug': 'Zhou-Yujing114514/deepseek-harness-linux', 'name': 'DeepSeek Harness Linux', 'license': 'MIT', 'domain': 'model-family', 'summary': 'First-class Linux packaging for DeepSeek Harness desktop — AppImage, .deb, .tar.gz for x64/arm64, built by native CI.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_zhou_yujing114514_deepseek_harness_linux_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhou_yujing114514_deepseek_harness_linux_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhou_yujing114514_deepseek_harness_linux_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhou_yujing114514_deepseek_harness_linux_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhou_yujing114514_deepseek_harness_linux_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhou_yujing114514_deepseek_harness_linux_available",
    "zhou_yujing114514_deepseek_harness_linux_get_info",
    "zhou_yujing114514_deepseek_harness_linux_memory_add",
    "zhou_yujing114514_deepseek_harness_linux_memory_search",
    "zhou_yujing114514_deepseek_harness_linux_run",
]
