"""LLM family adapters: gpt-oss, DeepSeek-V3.2, Qwen3, Kimi K2, GLM-4.5,
MiniMax-M2, OLMo and InternLM.

Each adapter exposes the same honest operations: info, license, variants,
template preview, tool-call parsing, local chat and self-test. Family-specific
behaviour (thinking toggles, reasoning modes, dialect) lives here.
"""
from __future__ import annotations

from typing import Any, Mapping, Sequence

from .. import catalog, runtime, templates, toolcalls
from ..spec import ModelHubError
from ._common import as_messages, as_tools, fail, ok, text_of

LLM_SLUGS = (
    "gpt_oss", "deepseek_v32", "qwen3", "kimi_k2", "glm_45",
    "minimax_m2", "olmo", "internlm",
)

_THINKING = {"qwen3", "glm_45", "deepseek_v32", "minimax_m2", "kimi_k2"}


def info(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    return ok(
        family=spec.to_dict(),
        runtime=runtime.pick_runtime(slug),
        template=templates.template_info(slug) if spec.template else None,
        integration="brain/model_hub/families/llm.py",
    )


def license_info(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    return ok(family=spec.slug, name=spec.name, license=spec.license.to_dict(),
              repo=spec.repo, verified_on=spec.verified_on,
              code_copy_allowed=spec.license.code_copy_allowed)


def variants(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    return ok(family=spec.slug, variants=[v.to_dict() for v in spec.variants])


def render(slug: str, messages: Any, tools: Any = None,
           enable_thinking: bool | None = None,
           reasoning_effort: str | None = None,
           add_generation_prompt: bool = True) -> dict[str, Any]:
    spec = catalog.get(slug)
    if spec.slug == "gpt_oss":
        from . import formats
        result = formats.harmony_encode(
            messages, tools, reasoning_effort or "medium",
            system="You are OKTIMAS, a precise reasoning assistant.",
        )
        result.update({"template": "harmony", "source": "native-harmony",
                       "license": spec.license.spdx, "notes": spec.notes})
        return result
    result = templates.render(
        slug, as_messages(messages), tools=as_tools(tools),
        add_generation_prompt=add_generation_prompt,
        enable_thinking=enable_thinking,
        reasoning_effort=reasoning_effort,
    )
    if spec.slug == "glm_45" and enable_thinking is False:
        result["nothink"] = True
    if spec.slug == "deepseek_v32":
        result["mode"] = "reasoning" if enable_thinking is not False else "non_reasoning"
    return result


def parse(slug: str, text: str, strict: bool = False) -> dict[str, Any]:
    spec = catalog.get(slug)
    if not spec.tool_dialect:
        return ok(family=spec.slug, calls=[], dialect="", note="no native tool dialect")
    calls = toolcalls.parse(text_of(text), spec.tool_dialect, strict=strict)
    return ok(family=spec.slug, dialect=spec.tool_dialect,
              calls=[c.to_dict() for c in calls])


def chat(slug: str, model_id: str, messages: Any, max_new_tokens: int = 256,
         device: str = "auto", enable_thinking: bool | None = None,
         confirm: str = "", remember: bool = False) -> dict[str, Any]:
    spec = catalog.get(slug)
    if spec.slug == "gpt_oss":
        # gpt-oss uses Harmony; the Transformers adapter can still run the
        # local checkpoint, but the caller must parse Harmony output itself.
        pass
    return runtime.local_chat(
        slug, model_id, as_messages(messages),
        max_new_tokens=max_new_tokens, device=device,
        enable_thinking=enable_thinking, confirm=confirm, remember=remember,
    )


def reasoning_modes(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    if spec.slug == "deepseek_v32":
        return ok(family=spec.slug, modes={
            "reasoning": {"enable_thinking": True,
                          "note": "thinking tokens before the final answer"},
            "non_reasoning": {"enable_thinking": False,
                              "note": "direct answer, lower latency"},
        })
    if spec.slug == "qwen3":
        return ok(family=spec.slug, modes={
            "thinking": {"enable_thinking": True},
            "non_thinking": {"enable_thinking": False},
        })
    if spec.slug == "glm_45":
        return ok(family=spec.slug, modes={
            "thinking": {"enable_thinking": True},
            "nothink": {"enable_thinking": False, "user_suffix": "/nothink"},
        })
    if spec.slug == "minimax_m2":
        return ok(family=spec.slug, modes={
            "interleaved_thinking": {"note": "reasoning_content rendered per assistant turn"},
        })
    if spec.slug == "kimi_k2":
        return ok(family=spec.slug, modes={
            "instruct": {"note": "Kimi-K2-Instruct"},
            "thinking": {"note": "Kimi-K2-Thinking"},
        })
    if spec.slug == "gpt_oss":
        return ok(family=spec.slug, modes={
            "low": {"reasoning_effort": "low"},
            "medium": {"reasoning_effort": "medium"},
            "high": {"reasoning_effort": "high"},
        })
    return ok(family=spec.slug, modes={"default": {}})


def selftest(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    checks = []
    checks.append({"check": "catalog", "ok": spec.slug in catalog.SLUGS})
    if spec.template:
        try:
            rendered = templates.render(
                slug,
                [{"role": "user", "content": "Reply with salaam."}],
                add_generation_prompt=True,
            )
            checks.append({"check": "template", "ok": bool(rendered["text"]),
                           "chars": rendered["chars"], "source": rendered["source"]})
        except Exception as exc:  # noqa: BLE001
            checks.append({"check": "template", "ok": False, "error": str(exc)[:160]})
    if spec.tool_dialect:
        sample = {
            "qwen_json": '<tool_call>{"name":"ping","arguments":{"x":1}}</tool_call>',
            "chatml_json": '<tool_call>{"name":"ping","arguments":{"x":1}}</tool_call>',
            "qwen_coder_xml": "<tool_call><function=ping><parameter=x>\n1\n</parameter></function></tool_call>",
            "glm_xml": "<tool_call>ping<arg_key>x</arg_key><arg_value>1</arg_value></tool_call>",
            "kimi": "<|tool_call_begin|>functions.ping:0<|tool_call_argument_begin|>{\"x\":1}<|tool_call_end|>",
            "minimax": '<minimax:tool_call><invoke name="ping"><parameter name="x">1</parameter></invoke></minimax:tool_call>',
            "mistral": '[TOOL_CALLS] [{"name":"ping","arguments":{"x":1},"id":"call00001"}]',
            "granite": '<|tool_call|>[{"name":"ping","arguments":{"x":1}}]',
            "hermes": '<tool_call>{"name":"ping","arguments":{"x":1}}</tool_call>',
            "xlam": '<tool_call>{"name":"ping","arguments":{"x":1}}</tool_call>',
            "harmony": '<|channel|>commentary to=functions.ping<|constrain|>json<|message|>{"x":1}<|call|>',
            "deepseek": '<|tool▁calls▁begin|><|tool▁call▁begin|>function▁sep▁|>ping\n```json\n{"x":1}\n```<|tool▁call▁end|><|tool▁calls▁end|>',
            "molmo_points": '<point x="12" y="34" alt="target">',
        }.get(spec.tool_dialect, "")
        if sample:
            try:
                calls = toolcalls.parse(sample, spec.tool_dialect)
                checks.append({"check": "tool_parser", "ok": bool(calls),
                               "calls": len(calls)})
            except Exception as exc:  # noqa: BLE001
                checks.append({"check": "tool_parser", "ok": False,
                               "error": str(exc)[:160]})
    return ok(family=spec.slug, checks=checks,
              passed=all(c.get("ok") for c in checks))


def dispatch(slug: str, op: str = "info", text: str = "", messages: Any = None,
             tools: Any = None, model_id: str = "", max_new_tokens: int = 256,
             device: str = "auto", enable_thinking: bool | None = None,
             reasoning_effort: str | None = None, confirm: str = "",
             remember: bool = False, strict: bool = False,
             **extra: Any) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    try:
        if operation in ("info", "status", "check"):
            return info(slug)
        if operation in ("license", "licence", "attribution"):
            return license_info(slug)
        if operation in ("variants", "models"):
            return variants(slug)
        if operation in ("template", "render", "prompt"):
            return render(slug, messages, tools, enable_thinking, reasoning_effort)
        if operation in ("parse", "tool_calls", "tools"):
            return parse(slug, text, strict=strict)
        if operation in ("modes", "reasoning"):
            return reasoning_modes(slug)
        if operation in ("chat", "run", "infer"):
            return chat(slug, model_id, messages, max_new_tokens=max_new_tokens,
                        device=device, enable_thinking=enable_thinking,
                        confirm=confirm, remember=remember)
        if operation in ("selftest", "test"):
            return selftest(slug)
        return fail("unknown op: %s" % op,
                    ops=["info", "license", "variants", "template", "parse",
                         "modes", "chat", "selftest"])
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), family=slug, op=operation)


def tool_llm_family(slug: str, op: str = "info", text: str = "", messages: Any = None,
                    tools: Any = None, model_id: str = "", max_new_tokens: int = 256,
                    device: str = "auto", enable_thinking: bool | None = None,
                    reasoning_effort: str | None = None, confirm: str = "",
                    remember: bool = False, strict: bool = False) -> dict[str, Any]:
    return dispatch(slug, op=op, text=text, messages=messages, tools=tools,
                    model_id=model_id, max_new_tokens=max_new_tokens, device=device,
                    enable_thinking=enable_thinking, reasoning_effort=reasoning_effort,
                    confirm=confirm, remember=remember, strict=strict)
