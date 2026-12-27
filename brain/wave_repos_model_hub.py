"""Lazy registry for the OKTIMAS Model Hub (20 requested repos).

Every entry imports `brain.model_hub` only when the tool is actually called, so
startup stays light. Names are namespaced `model_hub_*` to avoid colliding with
the pre-existing `qwen3`, `deepseek_v3`, `molmo`, `qwen3_vl` and `empire_*`
tools, which are intentionally left untouched.

Licenses were verified against upstream LICENSE files on 2026-12-04. Where a
repository has no usable LICENSE file (AIOS empty file, ROMA missing file,
Qwen3/Qwen3-Coder GitHub repos without a root license), OKTIMAS ships an
independent native implementation and does not copy upstream code.
"""

from __future__ import annotations

import json
from typing import Any

BEGIN_MARKER = "BEGIN MODEL HUB"

# slug -> (display name, kind, license, repo)
FAMILIES: dict[str, tuple[str, str, str, str]] = {
    "gpt_oss": ("OpenAI gpt-oss", "llm", "Apache-2.0",
                "https://github.com/openai/gpt-oss"),
    "deepseek_v32": ("DeepSeek-V3.2", "llm", "MIT",
                     "https://github.com/deepseek-ai/DeepSeek-V3.2"),
    "qwen3": ("Qwen3", "llm", "Apache-2.0 (weights)",
              "https://github.com/QwenLM/Qwen3"),
    "kimi_k2": ("Kimi K2", "llm", "Modified-MIT",
                "https://github.com/MoonshotAI/Kimi-K2"),
    "glm_45": ("GLM-4.5", "llm", "Apache-2.0",
               "https://github.com/zai-org/GLM-4.5"),
    "minimax_m2": ("MiniMax-M2", "llm", "MIT",
                   "https://github.com/MiniMax-AI/MiniMax-M2"),
    "qwen3_coder": ("Qwen3-Coder", "code", "Apache-2.0 (weights)",
                    "https://github.com/QwenLM/Qwen3-Coder"),
    "qwen3_vl": ("Qwen3-VL", "vlm", "Apache-2.0",
                 "https://github.com/QwenLM/Qwen3-VL"),
    "molmo": ("Molmo", "vlm", "Apache-2.0",
              "https://github.com/allenai/molmo"),
    "olmo": ("OLMo", "llm", "Apache-2.0",
             "https://github.com/allenai/OLMo"),
    "internlm": ("InternLM", "llm", "Apache-2.0",
                 "https://github.com/InternLM/InternLM"),
    "granite_code": ("IBM Granite Code", "code", "Apache-2.0",
                     "https://github.com/ibm-granite/granite-code-models"),
    "xlam": ("Salesforce xLAM", "format", "Apache-2.0",
             "https://github.com/SalesforceAIResearch/xLAM"),
    "hermes_fc": ("Hermes Function Calling", "format", "MIT",
                  "https://github.com/NousResearch/Hermes-Function-Calling"),
    "harmony": ("OpenAI Harmony", "format", "Apache-2.0",
                "https://github.com/openai/harmony"),
    "mistral_common": ("Mistral Common", "format", "Apache-2.0",
                       "https://github.com/mistralai/mistral-common"),
}

AGENTS: dict[str, tuple[str, str, str]] = {
    "deepagents": ("LangChain Deep Agents", "MIT",
                   "https://github.com/langchain-ai/deepagents"),
    "aios": ("AIOS (Agent OS)", "NOASSERTION (native only)",
             "https://github.com/agiresearch/AIOS"),
    "roma": ("ROMA", "Apache-2.0 (README; native only)",
             "https://github.com/sentient-agi/ROMA"),
    "agentlite": ("Salesforce AgentLite", "Apache-2.0",
                  "https://github.com/SalesforceAIResearch/AgentLite"),
}

_ALL_PARAMS = [
    "op", "slug", "text", "messages", "tools", "model_id", "max_new_tokens",
    "device", "enable_thinking", "reasoning_effort", "confirm", "remember",
    "strict", "query", "kind", "local_only", "images", "videos", "target",
    "image_size", "prefix", "suffix", "file_path", "repo", "files", "goal",
    "tests", "language", "max_chars", "include_body", "system", "max_tasks",
    "name", "action", "payload", "priority", "depends_on", "key", "value",
    "k", "agent_id", "operation", "kwargs", "tool", "args", "limit", "path",
    "content", "breadth", "max_depth", "max_steps",
]


def _json(value: Any, default: Any = None) -> Any:
    if value is None or value == "":
        return default
    if isinstance(value, (list, dict)):
        return value
    if isinstance(value, str):
        try:
            return json.loads(value)
        except json.JSONDecodeError:
            return default
    return value


def _bool(value: Any, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value).strip().lower() in ("1", "true", "yes", "y", "on")


def _call_family(slug: str, op: str = "info", text: str = "", messages: Any = None,
                 tools: Any = None, model_id: str = "", max_new_tokens: int = 256,
                 device: str = "auto", enable_thinking: Any = None,
                 reasoning_effort: str | None = None, confirm: str = "",
                 remember: Any = False, strict: Any = False, query: str = "",
                 kind: str = "", local_only: Any = False, images: Any = None,
                 videos: Any = None, target: str = "", image_size: str = "",
                 prefix: str = "", suffix: str = "", file_path: str = "",
                 repo: str = "", files: Any = None, goal: str = "",
                 tests: str = "", language: str = "", max_chars: int = 6000,
                 include_body: Any = False, system: str = "",
                 **_: Any) -> dict[str, Any]:
    from brain.model_hub import dispatch
    thinking = None if enable_thinking in (None, "") else _bool(enable_thinking)
    return dispatch(
        op=op or "info", slug=slug, text=text or "", messages=_json(messages),
        tools=_json(tools), model_id=model_id, max_new_tokens=int(max_new_tokens),
        device=device, enable_thinking=thinking, reasoning_effort=reasoning_effort,
        confirm=confirm, remember=_bool(remember), strict=_bool(strict),
        query=query or "", kind=kind or "", local_only=_bool(local_only),
        images=_json(images), videos=_json(videos), target=target or "",
        image_size=image_size or "", prefix=prefix or "", suffix=suffix or "",
        file_path=file_path or "", repo=repo or "", files=_json(files),
        goal=goal or "", tests=tests or "", language=language or "",
        max_chars=int(max_chars), include_body=_bool(include_body),
        system=system or "",
    )


def _call_agent(slug: str, op: str = "status", **kwargs: Any) -> dict[str, Any]:
    from brain.model_hub.agents import (tool_agentlite, tool_aios,
                                        tool_deepagents, tool_roma)
    handlers = {
        "aios": tool_aios,
        "roma": tool_roma,
        "agentlite": tool_agentlite,
        "deepagents": tool_deepagents,
    }
    handler = handlers[slug]
    payload = {key: value for key, value in kwargs.items() if value not in (None, "")}
    if "payload" in payload:
        payload["payload"] = _json(payload["payload"], {})
    if "depends_on" in payload:
        payload["depends_on"] = _json(payload["depends_on"], [])
    if "args" in payload:
        payload["args"] = _json(payload["args"], {})
    if "messages" in payload:
        payload["messages"] = _json(payload["messages"], [])
    if "kwargs" in payload:
        payload["kwargs"] = _json(payload["kwargs"], {})
    return handler(op=op or "status", **payload)


def model_hub_tool(op: str = "status", slug: str = "", text: str = "",
                   messages: Any = None, tools: Any = None, model_id: str = "",
                   max_new_tokens: int = 256, device: str = "auto",
                   enable_thinking: Any = None, reasoning_effort: str | None = None,
                   confirm: str = "", remember: Any = False, strict: Any = False,
                   query: str = "", kind: str = "", local_only: Any = False,
                   images: Any = None, videos: Any = None, target: str = "",
                   image_size: str = "", prefix: str = "", suffix: str = "",
                   file_path: str = "", repo: str = "", files: Any = None,
                   goal: str = "", tests: str = "", language: str = "",
                   max_chars: int = 6000, include_body: Any = False,
                   system: str = "", **_: Any) -> dict[str, Any]:
    from brain.model_hub import dispatch
    thinking = None if enable_thinking in (None, "") else _bool(enable_thinking)
    return dispatch(
        op=op or "status", slug=slug or "", text=text or "",
        messages=_json(messages), tools=_json(tools), model_id=model_id,
        max_new_tokens=int(max_new_tokens), device=device,
        enable_thinking=thinking, reasoning_effort=reasoning_effort,
        confirm=confirm, remember=_bool(remember), strict=_bool(strict),
        query=query or "", kind=kind or "", local_only=_bool(local_only),
        images=_json(images), videos=_json(videos), target=target or "",
        image_size=image_size or "", prefix=prefix or "", suffix=suffix or "",
        file_path=file_path or "", repo=repo or "", files=_json(files),
        goal=goal or "", tests=tests or "", language=language or "",
        max_chars=int(max_chars), include_body=_bool(include_body),
        system=system or "",
    )


def wave_repo_tools() -> dict[str, dict[str, Any]]:
    tools: dict[str, dict[str, Any]] = {
        "model_hub": {
            "func": model_hub_tool,
            "desc": ("OKTIMAS Model Hub: 20 native model/agent integrations "
                     "(gpt-oss, DeepSeek, Qwen3, Kimi, GLM, MiniMax, Coder, VL, "
                     "Molmo, OLMo, InternLM, Granite, xLAM, Hermes, Harmony, "
                     "Mistral, deepagents, AIOS, ROMA, AgentLite). Ops: status, "
                     "list, info, license, variants, recommend, selftest, "
                     "render, parse, chat, modes, fim, repo, task, image, "
                     "ground, points, encode, validate."),
            "params": list(_ALL_PARAMS),
        },
        "model_hub_status": {
            "func": lambda op="status", **_: model_hub_tool(op=op),
            "desc": "Model Hub honest status: catalog counts, local runtime "
                    "availability, vendored templates, agent availability.",
            "params": ["op"],
        },
    }
    for slug, (name, kind, lic, repo) in FAMILIES.items():
        tools["model_hub_" + slug] = {
            "func": (lambda op="info", _s=slug, **kw: _call_family(_s, op=op, **kw)),
            "desc": (f"{name} native integration ({kind}, {lic}). Ops: info, "
                     f"license, variants, template, parse, modes, chat, selftest, "
                     f"fim/repo/task for code, image/ground/points for vision. "
                     f"Source: {repo}"),
            "params": list(_ALL_PARAMS),
        }
    for slug, (name, lic, repo) in AGENTS.items():
        tools["model_hub_" + slug] = {
            "func": (lambda op="status", _s=slug, **kw: _call_agent(_s, op=op, **kw)),
            "desc": (f"{name} agent integration ({lic}). Ops: status/info, plan, "
                     f"run, trace, fs_read/fs_write/fs_list, memory, submit, "
                     f"syscall, reset. Source: {repo}"),
            "params": list(_ALL_PARAMS),
        }
    return tools
