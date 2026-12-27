"""Function-calling / response-format adapters.

* xLAM and Hermes: JSON-schema tool prompts + <tool_call> parsing.
* Harmony: native encoder/parser for gpt-oss channels, reasoning effort and
  commentary tool calls.
* Mistral Common: [INST]/[TOOL_CALLS] validation, optional upstream package.
"""
from __future__ import annotations

import json
import re
from typing import Any, Mapping, Sequence

from .. import catalog, templates, toolcalls
from . import llm
from ._common import as_json, as_messages, as_tools, fail, ok, text_of

FORMAT_SLUGS = ("xlam", "hermes_fc", "harmony", "mistral_common")

_HARMONY = {
    "start": "<|start|>",
    "end": "<|end|>",
    "message": "<|message|>",
    "channel": "<|channel|>",
    "constrain": "<|constrain|>",
    "call": "<|call|>",
    "return": "<|return|>",
}


def normalize_tools(tools: Any) -> list[dict[str, Any]]:
    data = as_tools(tools)
    out = []
    for tool in data:
        fn = tool.get("function") if isinstance(tool.get("function"), Mapping) else tool
        name = str(fn.get("name", "")).strip()
        if not name:
            continue
        out.append({
            "type": "function",
            "function": {
                "name": name,
                "description": str(fn.get("description", "")),
                "parameters": fn.get("parameters") or {"type": "object", "properties": {}},
            },
        })
    return out


def prompt(slug: str, query: str, tools: Any = None,
           system: str = "You are OKTIMAS, a precise tool-using agent.") -> dict[str, Any]:
    spec = catalog.get(slug)
    tool_list = normalize_tools(tools)
    rendered = templates.render(
        slug,
        [{"role": "system", "content": system},
         {"role": "user", "content": query or "Choose the right tool."}],
        tools=tool_list, add_generation_prompt=True)
    rendered["tool_count"] = len(tool_list)
    return rendered


def validate_calls(slug: str, text: str, tools: Any = None,
                   strict: bool = False) -> dict[str, Any]:
    spec = catalog.get(slug)
    calls = toolcalls.parse(text_of(text), spec.tool_dialect, strict=strict)
    report = toolcalls.validate(calls, normalize_tools(tools))
    return ok(family=spec.slug, dialect=spec.tool_dialect,
              calls=[c.to_dict() for c in calls], validation=report)


def harmony_encode(messages: Any, tools: Any = None, reasoning_effort: str = "medium",
                   system: str = "") -> dict[str, Any]:
    """Encode a conversation into OpenAI Harmony tokens (gpt-oss)."""
    msgs = as_messages(messages)
    effort = (reasoning_effort or "medium").strip().lower()
    if effort not in ("low", "medium", "high"):
        raise ValueError("reasoning_effort must be low, medium or high")
    tool_list = normalize_tools(tools)
    system_parts = [system.strip()] if system.strip() else []
    system_parts.append("Reasoning: %s." % effort)
    if tool_list:
        system_parts.append("Tools are available in the functions namespace.")
    out = [_HARMONY["start"] + "system" + _HARMONY["message"]
           + "\n".join(system_parts) + _HARMONY["end"]]
    for message in msgs:
        role = message["role"]
        content = text_of(message.get("content", ""))
        if role in ("system", "developer"):
            out.append(_HARMONY["start"] + "system" + _HARMONY["message"]
                       + content + _HARMONY["end"])
        elif role == "user":
            out.append(_HARMONY["start"] + "user" + _HARMONY["message"]
                       + content + _HARMONY["end"])
        elif role == "assistant":
            reasoning = text_of(message.get("reasoning_content", ""))
            if reasoning:
                out.append(_HARMONY["start"] + "assistant" + _HARMONY["channel"]
                           + "analysis" + _HARMONY["message"] + reasoning
                           + _HARMONY["end"])
            if content:
                out.append(_HARMONY["start"] + "assistant" + _HARMONY["channel"]
                           + "final" + _HARMONY["message"] + content
                           + _HARMONY["end"])
            for call in message.get("tool_calls") or []:
                fn = call.get("function", call)
                out.append(
                    _HARMONY["start"] + "assistant" + _HARMONY["channel"]
                    + "commentary to=functions." + str(fn.get("name", ""))
                    + _HARMONY["constrain"] + "json" + _HARMONY["message"]
                    + json.dumps(fn.get("arguments", {}), ensure_ascii=False)
                    + _HARMONY["call"])
        elif role == "tool":
            out.append(_HARMONY["start"] + "tool" + _HARMONY["message"]
                       + content + _HARMONY["end"])
        else:
            raise ValueError("unsupported Harmony role: %s" % role)
    out.append(_HARMONY["start"] + "assistant")
    return ok(family="harmony", text="".join(out), reasoning_effort=effort,
              tool_count=len(tool_list), chars=sum(len(x) for x in out))


def harmony_decode(text: str, strict: bool = False) -> dict[str, Any]:
    raw = text_of(text)
    calls = toolcalls.parse_harmony(raw, strict=strict)
    final = []
    for match in re.finditer(
        r"<\|channel\|>final<\|message\|>(.*?)(?=<\|end\|>|<\|return\|>|$)", raw, re.S
    ):
        final.append(match.group(1))
    analysis = []
    for match in re.finditer(
        r"<\|channel\|>analysis<\|message\|>(.*?)(?=<\|end\|>|<\|return\|>|$)", raw, re.S
    ):
        analysis.append(match.group(1))
    return ok(family="harmony", calls=[c.to_dict() for c in calls],
              final="".join(final), analysis="".join(analysis),
              channels={"final": len(final), "analysis": len(analysis),
                        "tool_calls": len(calls)})


def mistral_check(text: str) -> dict[str, Any]:
    raw = text_of(text)
    checks = {
        "has_inst": "[INST]" in raw,
        "has_inst_close": "[/INST]" in raw,
        "has_tool_calls": "[TOOL_CALLS]" in raw,
        "has_tool_results": "[TOOL_RESULTS]" in raw,
    }
    problems = []
    if checks["has_tool_calls"]:
        try:
            parsed = toolcalls.parse_mistral(raw, strict=True)
        except Exception as exc:  # noqa: BLE001
            parsed = []
            problems.append("tool-call JSON invalid: %s" % str(exc)[:120])
        for call in parsed:
            if call.call_id and len(call.call_id) != 9:
                problems.append("tool call id must be 9 chars: %r" % call.call_id)
    if checks["has_inst"] and not checks["has_inst_close"]:
        problems.append("unclosed [INST] block")
    try:
        import mistral_common  # noqa: F401
        package = True
    except Exception:  # noqa: BLE001
        package = False
    return ok(family="mistral_common", checks=checks, package_installed=package,
              problems=problems, valid=not problems,
              note="tokenizer validation uses mistral_common when installed")


def dispatch(slug: str, op: str = "info", text: str = "", messages: Any = None,
             tools: Any = None, query: str = "", system: str = "",
             reasoning_effort: str = "medium", strict: bool = False,
             model_id: str = "", max_new_tokens: int = 256, device: str = "auto",
             confirm: str = "", remember: bool = False, **extra: Any) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    try:
        if slug == "harmony" and operation in ("prompt", "render", "template"):
            return harmony_encode(messages, tools, reasoning_effort, system)
        if operation in ("prompt", "render", "template"):
            return prompt(slug, query or text, tools, system or
                          "You are OKTIMAS, a precise tool-using agent.")
        if operation in ("parse", "validate", "tool_calls", "calls"):
            if slug == "harmony":
                return harmony_decode(text, strict=strict)
            if slug == "mistral_common":
                return mistral_check(text)
            return validate_calls(slug, text, tools, strict=strict)
        if operation in ("encode", "harmony_encode") and slug == "harmony":
            return harmony_encode(messages, tools, reasoning_effort, system)
        if operation in ("decode", "harmony_decode") and slug == "harmony":
            return harmony_decode(text, strict=strict)
        if operation in ("mistral_check", "check") and slug == "mistral_common":
            return mistral_check(text)
        return llm.dispatch(slug, op=op, text=text, messages=messages, tools=tools,
                            model_id=model_id, max_new_tokens=max_new_tokens,
                            device=device, confirm=confirm, remember=remember,
                            strict=strict)
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), family=slug, op=operation)


def tool_format_family(slug: str, op: str = "info", text: str = "", messages: Any = None,
                       tools: Any = None, query: str = "", system: str = "",
                       reasoning_effort: str = "medium", strict: bool = False,
                       model_id: str = "", max_new_tokens: int = 256, device: str = "auto",
                       confirm: str = "", remember: bool = False) -> dict[str, Any]:
    return dispatch(slug, op=op, text=text, messages=messages, tools=tools,
                    query=query, system=system, reasoning_effort=reasoning_effort,
                    strict=strict, model_id=model_id, max_new_tokens=max_new_tokens,
                    device=device, confirm=confirm, remember=remember)
