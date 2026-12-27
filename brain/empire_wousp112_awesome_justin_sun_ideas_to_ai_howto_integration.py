"""Awesome Justin Sun Ideas To AI Howto integration for OKTIMAS (4640/550) — prompt-optimization.

Upstream : https://github.com/wousp112/awesome-justin-sun-ideas-to-ai-howto
License  : CC-BY-4.0
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 孙学，零成本安装。把孙宇晨三期访谈（邵艾伦、金明、Kevin Follonier）里能动手的观点写成 30 篇照着就能跑的 AI 教程，每句原话都能点回视频，工具标了价格和国内能不能用，也能一行命令装成 skill.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4640, 'slug': 'wousp112/awesome-justin-sun-ideas-to-ai-howto', 'name': 'Awesome Justin Sun Ideas To AI Howto', 'license': 'CC-BY-4.0', 'domain': 'prompt-optimization', 'summary': '孙学，零成本安装。把孙宇晨三期访谈（邵艾伦、金明、Kevin Follonier）里能动手的观点写成 30 篇照着就能跑的 AI 教程，每句原话都能点回视频，工具标了价格和国内能不能用，也能一行命令装成 skill.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution 4.0 International'}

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


def is_wousp112_awesome_justin_sun_ideas_to_ai_howto_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def wousp112_awesome_justin_sun_ideas_to_ai_howto_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def wousp112_awesome_justin_sun_ideas_to_ai_howto_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def wousp112_awesome_justin_sun_ideas_to_ai_howto_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def wousp112_awesome_justin_sun_ideas_to_ai_howto_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_wousp112_awesome_justin_sun_ideas_to_ai_howto_available",
    "wousp112_awesome_justin_sun_ideas_to_ai_howto_get_info",
    "wousp112_awesome_justin_sun_ideas_to_ai_howto_memory_add",
    "wousp112_awesome_justin_sun_ideas_to_ai_howto_memory_search",
    "wousp112_awesome_justin_sun_ideas_to_ai_howto_run",
]
