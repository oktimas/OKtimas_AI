"""py-xiaozhi integration for OKTIMAS (3055/550) — voice-stack.

Upstream : https://github.com/huangjunsen0406/py-xiaozhi
License  : MIT
Tier     : native-offline
Ops      : demo | agent_spec | voice_asr_plan | voice_tts_plan | wakeword_plan | voice_assistant_plan | alignment_plan_speech

What OKTIMAS does with it: Open-source AI assistant ecosystem with MCP integrations, multimodal workflows, IoT and cross-platform voice.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3055, 'slug': 'huangjunsen0406/py-xiaozhi', 'name': 'py-xiaozhi', 'license': 'MIT', 'domain': 'voice-stack', 'summary': 'Open-source AI assistant ecosystem with MCP integrations, multimodal workflows, IoT and cross-platform voice.', 'extra_ops': ['agent_spec'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_huangjunsen0406_py_xiaozhi_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def huangjunsen0406_py_xiaozhi_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def huangjunsen0406_py_xiaozhi_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def huangjunsen0406_py_xiaozhi_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def huangjunsen0406_py_xiaozhi_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_huangjunsen0406_py_xiaozhi_available",
    "huangjunsen0406_py_xiaozhi_get_info",
    "huangjunsen0406_py_xiaozhi_memory_add",
    "huangjunsen0406_py_xiaozhi_memory_search",
    "huangjunsen0406_py_xiaozhi_run",
]
