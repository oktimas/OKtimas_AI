"""OKTIMAS Model Hub — one native, tested surface for 20 model/agent repos.

Public API:
    from brain.model_hub import dispatch, status, selftest
    dispatch("status")
    dispatch("render", slug="qwen3", messages=[...])
"""
from __future__ import annotations

from . import catalog, families, runtime, templates, toolcalls
from .spec import (FamilySpec, LicenseBlockedError, LicenseInfo, ModelHubError,
                   TemplateRenderError, UnknownFamilyError, Variant)

__all__ = [
    "catalog", "families", "runtime", "templates", "toolcalls",
    "FamilySpec", "LicenseInfo", "Variant", "ModelHubError",
    "UnknownFamilyError", "TemplateRenderError", "LicenseBlockedError",
    "dispatch", "status", "selftest", "recommend",
]


def _jsonable(value):
    return value


def status() -> dict:
    return {
        "ok": True,
        "catalog": catalog.catalog_summary(),
        "runtime": runtime.runtime_status(),
        "templates": templates.list_templates(),
        "agents": {
            "aios": True, "roma": True, "agentlite": True,
            "deepagents_upstream": __import__(
                "brain.model_hub.agents.deepagents_native",
                fromlist=["available"]).available(),
        },
        "safety": {"weights_download": False, "remote_endpoint_default": "refused",
                   "code_copy_respected": True},
    }


def info(slug: str) -> dict:
    spec = catalog.get(slug)
    return {"ok": True, "family": spec.to_dict(),
            "runtime": runtime.pick_runtime(slug),
            "template": templates.template_info(slug) if spec.template else None}


def recommend(task: str = "", kind: str = "", local_only: bool = False) -> dict:
    text = (task or "").lower()
    picks: list[dict] = []

    def add(slug: str, reason: str, score: int) -> None:
        spec = catalog.get(slug)
        if kind and spec.kind != kind:
            return
        picks.append({"slug": slug, "name": spec.name, "kind": spec.kind,
                      "reason": reason, "score": score,
                      "license": spec.license.spdx})

    keywords = {
        "qwen3_coder": ("code", "coding", "repo", "bug", "refactor", "fim", "program"),
        "granite_code": ("code", "coding", "enterprise", "fim", "java", "sql"),
        "deepseek_v32": ("reason", "math", "long context", "reasoning", "plan"),
        "qwen3": ("local", "offline", "general", "chat", "multilingual", "cheap"),
        "kimi_k2": ("agent", "tool", "long context", "256k", "agentic"),
        "glm_45": ("agent", "tool", "reasoning", "chinese", "agentic"),
        "minimax_m2": ("coding", "agent", "interleaved", "reasoning"),
        "qwen3_vl": ("image", "vision", "video", "ocr", "screenshot", "grounding"),
        "molmo": ("point", "grounding", "image", "vision", "ui"),
        "olmo": ("open", "research", "reproducible", "fully open"),
        "internlm": ("multilingual", "tool", "chinese", "general"),
        "xlam": ("function", "tool", "json schema", "api"),
        "hermes_fc": ("function", "tool", "json schema", "multi-turn"),
        "harmony": ("gpt-oss", "harmony", "channel", "reasoning effort"),
        "mistral_common": ("mistral", "tokenizer", "inst", "function"),
        "deepagents": ("subagent", "plan", "delegate", "filesystem", "agent"),
        "aios": ("kernel", "scheduler", "agent os", "memory manager", "syscall"),
        "roma": ("recursive", "decompose", "verify", "task tree", "agent"),
        "agentlite": ("task graph", "planner", "executor", "agent", "lightweight"),
    }
    for slug, words in keywords.items():
        score = sum(1 for word in words if word in text)
        if score:
            if local_only and slug in ("kimi_k2", "minimax_m2", "deepseek_v32"):
                continue
            add(slug, "matched: " + ", ".join(w for w in words if w in text), score)
    picks.sort(key=lambda p: (-p["score"], p["slug"]))
    if not picks:
        add("qwen3", "safe general-purpose default", 1)
    return {"ok": True, "task": task, "kind": kind, "recommendations": picks[:8]}


def dispatch(op: str = "status", slug: str = "", text: str = "", messages=None,
             tools=None, model_id: str = "", max_new_tokens: int = 256,
             device: str = "auto", enable_thinking=None, reasoning_effort=None,
             confirm: str = "", remember: bool = False, strict: bool = False,
             query: str = "", kind: str = "", local_only: bool = False,
             **kwargs) -> dict:
    operation = (op or "status").strip().lower()
    try:
        if operation in ("status", "info_all") or (operation == "check" and not slug):
            return status()
        if operation in ("list", "families"):
            return {"ok": True, "families": [s.to_dict() for s in catalog.FAMILIES
                                             if not kind or s.kind == kind]}
        if operation in ("family", "info", "show"):
            return info(slug)
        if operation in ("license", "licence", "attribution"):
            spec = catalog.get(slug)
            return {"ok": True, "family": spec.slug, "license": spec.license.to_dict(),
                    "repo": spec.repo, "verified_on": spec.verified_on}
        if operation in ("variants", "models"):
            spec = catalog.get(slug)
            return {"ok": True, "family": spec.slug,
                    "variants": [v.to_dict() for v in spec.variants]}
        if operation in ("recommend", "route"):
            return recommend(query or text or slug, kind=kind, local_only=local_only)
        if operation in ("selftest", "test"):
            return selftest()
        if not slug:
            return {"ok": False, "error": "slug is required for op=%s" % op}
        return families.dispatch(
            slug, op=operation, text=text, messages=messages, tools=tools,
            model_id=model_id, max_new_tokens=max_new_tokens, device=device,
            enable_thinking=enable_thinking, reasoning_effort=reasoning_effort,
            confirm=confirm, remember=remember, strict=strict, query=query,
            **kwargs)
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc),
                "op": operation, "slug": slug}


def selftest() -> dict:
    results = {}
    for spec in catalog.FAMILIES:
        if spec.kind == "agent":
            continue
        from .families import llm
        results[spec.slug] = llm.selftest(spec.slug)
    agent_checks = {}
    try:
        from .agents import tool_agentlite, tool_aios, tool_roma
        agent_checks["aios"] = tool_aios(op="status")
        agent_checks["roma"] = tool_roma(op="demo")
        agent_checks["agentlite"] = tool_agentlite(op="demo")
        from .agents.deepagents_native import tool_deepagents
        agent_checks["deepagents"] = tool_deepagents(op="status")
    except Exception as exc:  # noqa: BLE001
        agent_checks["error"] = "%s: %s" % (type(exc).__name__, exc)
    passed = all(r.get("passed") for r in results.values())
    return {"ok": passed, "families": results, "agents": agent_checks,
            "passed_count": sum(1 for r in results.values() if r.get("passed")),
            "total": len(results)}
