"""Official chat-template rendering for the Model Hub.

Jinja templates are vendored verbatim from the upstream model repositories
(Apache-2.0 / MIT) with source URLs recorded in TEMPLATES.md. At runtime the
local tokenizer's own `apply_chat_template` always wins; this module exists for
offline prompt preview, routing and deterministic tests.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

from . import catalog
from .spec import FamilySpec, TemplateRenderError

try:  # jinja2 is a hard dependency of the project's templating stack
    from jinja2 import ChainableUndefined, Environment
    from jinja2.sandbox import SandboxedEnvironment
except Exception:  # pragma: no cover - honest degradation
    Environment = None  # type: ignore
    SandboxedEnvironment = None  # type: ignore
    ChainableUndefined = None  # type: ignore

_TEMPLATE_DIR = Path(__file__).with_name("templates")

_BOS = {
    "qwen3": "", "qwen3_coder": "", "qwen3_vl": "", "kimi_k2": "<|begin_of_text|>",
    "glm_45": "[gMASK]<sop>", "minimax_m2": "", "molmo": "", "olmo": "<|endoftext|>",
    "internlm": "<s>", "granite_code": "", "xlam": "", "hermes_fc": "<|im_start|>",
    "mistral": "<s>",
}
_EOS = {
    "qwen3": "<|im_end|>", "qwen3_coder": "<|im_end|>", "qwen3_vl": "<|im_end|>",
    "kimi_k2": "<|im_end|>", "glm_45": "<|endoftext|>", "minimax_m2": "[e~[",
    "molmo": "<|endoftext|>", "olmo": "<|endoftext|>", "internlm": "<|im_end|>",
    "granite_code": "<|end_of_text|>", "xlam": "<|im_end|>", "hermes_fc": "<|im_end|>",
    "mistral": "</s>",
}


def _json_filter(value: Any, indent: int | None = None, ensure_ascii: bool = False,
                 **_: Any) -> str:
    """Jinja `tojson` replacement that accepts the upstream ensure_ascii kwarg."""
    try:
        return json.dumps(value, ensure_ascii=ensure_ascii, indent=indent,
                          default=str, separators=(",", ":") if indent is None else None)
    except TypeError:
        return json.dumps(value, ensure_ascii=ensure_ascii, default=str)


def _raise_exception(message: str = "") -> None:
    raise TemplateRenderError(str(message or "template rejected the conversation"))


def _strftime_now(fmt: str = "%Y-%m-%d") -> str:
    return datetime.now(timezone.utc).strftime(fmt)


@lru_cache(maxsize=32)
def _environment() -> Any:
    if SandboxedEnvironment is None:
        raise TemplateRenderError("jinja2 is not installed")
    env = SandboxedEnvironment(
        autoescape=False,
        trim_blocks=False,
        lstrip_blocks=False,
        undefined=ChainableUndefined,
    )
    env.filters["tojson"] = _json_filter
    env.globals["raise_exception"] = _raise_exception
    env.globals["strftime_now"] = _strftime_now
    return env


@lru_cache(maxsize=32)
def load_template(stem: str) -> str:
    path = _TEMPLATE_DIR / (stem + ".jinja")
    if not path.exists():
        raise TemplateRenderError("no vendored template for %r" % stem)
    return path.read_text(encoding="utf-8")


def _as_mapping(message: Mapping[str, Any] | Any) -> dict[str, Any]:
    if not isinstance(message, Mapping):
        raise TemplateRenderError("each message must be a mapping")
    out = dict(message)
    role = out.get("role")
    if not isinstance(role, str) or not role:
        raise TemplateRenderError("each message needs a string role")
    out["role"] = role
    content = out.get("content", "")
    if content is None:
        content = ""
    if not isinstance(content, (str, list)):
        content = str(content)
    out["content"] = content
    tool_calls = out.get("tool_calls")
    if tool_calls:
        normalised = []
        for index, call in enumerate(tool_calls):
            if not isinstance(call, Mapping):
                raise TemplateRenderError("tool_calls entries must be mappings")
            item = dict(call)
            fn = item.get("function")
            if isinstance(fn, Mapping):
                fn = dict(fn)
            else:
                fn = {"name": item.get("name", ""), "arguments": item.get("arguments", {})}
            args = fn.get("arguments", {})
            if isinstance(args, str):
                try:
                    args = json.loads(args) if args.strip() else {}
                except json.JSONDecodeError:
                    args = {"__raw__": args}
            fn["arguments"] = args if isinstance(args, Mapping) else {"value": args}
            fn["name"] = str(fn.get("name", ""))
            item["function"] = fn
            if not item.get("id"):
                item["id"] = "call_%04x" % (index + 1)
            normalised.append(item)
        out["tool_calls"] = normalised
    if out.get("role") == "tool" and not out.get("tool_call_id"):
        out["tool_call_id"] = "call_0001"
    return out


def _normalise_tools(tools: Sequence[Mapping[str, Any]] | None) -> list[dict[str, Any]]:
    if not tools:
        return []
    out = []
    for tool in tools:
        if not isinstance(tool, Mapping):
            raise TemplateRenderError("tools entries must be mappings")
        item = dict(tool)
        if "function" not in item and "name" in item:
            item = {"type": "function", "function": dict(item)}
        if "function" in item and isinstance(item["function"], Mapping):
            fn = dict(item["function"])
            fn.setdefault("name", "")
            fn.setdefault("description", "")
            fn.setdefault("parameters", {"type": "object", "properties": {}})
            item["function"] = fn
            item.setdefault("type", "function")
        out.append(item)
    return out


def _fallback_deepseek(messages: Iterable[Mapping[str, Any]], add_generation_prompt: bool,
                       **_: Any) -> str:
    """DeepSeek-V3.x prompt fallback (tokenizer template always wins at runtime)."""
    parts: list[str] = ["<｜begin▁of▁sentence｜>"]
    for raw in messages:
        msg = _as_mapping(raw)
        role, content = msg["role"], msg.get("content", "")
        if role == "system":
            parts.append(str(content) + "\n\n")
        elif role == "user":
            parts.append("<｜User｜>" + str(content))
        elif role == "assistant":
            parts.append("<｜Assistant｜>" + str(content) + "<｜end▁of▁sentence｜>")
        elif role == "tool":
            parts.append("<｜tool▁output▁begin｜>" + str(content) + "<｜tool▁output▁end｜>")
        else:
            raise TemplateRenderError("unsupported DeepSeek role: %s" % role)
    if add_generation_prompt:
        parts.append("<｜Assistant｜>")
    return "".join(parts)


def render(slug: str, messages: Sequence[Mapping[str, Any]],
           tools: Sequence[Mapping[str, Any]] | None = None,
           add_generation_prompt: bool = True,
           enable_thinking: bool | None = None,
           reasoning_effort: str | None = None,
           bos_token: str | None = None,
           eos_token: str | None = None,
           now: str | None = None,
           **kwargs: Any) -> dict[str, Any]:
    """Render a prompt for one family. Returns text + provenance, never hides errors."""
    spec: FamilySpec = catalog.get(slug)
    msgs = [_as_mapping(m) for m in messages]
    if not msgs:
        raise TemplateRenderError("messages must not be empty")
    if spec.slug == "molmo":
        # Molmo requires strict user/assistant alternation and rejects system turns.
        if any(m["role"] not in ("user", "assistant") for m in msgs):
            raise TemplateRenderError("Molmo supports only user/assistant turns")
        if len(msgs) % 2 == 0:
            raise TemplateRenderError("Molmo conversation must start and end with user")
    context: dict[str, Any] = {
        "messages": msgs,
        "tools": _normalise_tools(tools),
        "add_generation_prompt": bool(add_generation_prompt),
        "bos_token": _BOS.get(spec.slug, "") if bos_token is None else bos_token,
        "eos_token": _EOS.get(spec.slug, "") if eos_token is None else eos_token,
    }
    if enable_thinking is not None:
        context["enable_thinking"] = bool(enable_thinking)
    if reasoning_effort is not None:
        context["reasoning_effort"] = str(reasoning_effort)
    if now:
        context["current_date"] = str(now)
    context.update({k: v for k, v in kwargs.items() if v is not None})

    if not spec.template:
        raise TemplateRenderError("%s has no chat template; use its native format module"
                                  % spec.name)
    if spec.template == "deepseek_v32":
        text = _fallback_deepseek(msgs, bool(add_generation_prompt))
        source = "native-fallback"
    else:
        try:
            template = _environment().from_string(load_template(spec.template))
            text = template.render(**context)
            source = "vendored-official"
        except TemplateRenderError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise TemplateRenderError("%s template failed: %s" % (spec.name, exc)) from exc
    return {
        "ok": True,
        "family": spec.slug,
        "name": spec.name,
        "template": spec.template,
        "source": source,
        "text": text,
        "chars": len(text),
        "tokens_estimate": max(1, len(text) // 4) if text else 0,
        "license": spec.license.spdx,
        "notes": spec.notes,
    }


def template_info(slug: str) -> dict[str, Any]:
    spec = catalog.get(slug)
    text = ""
    if spec.template and spec.template != "deepseek_v32":
        try:
            text = load_template(spec.template)
        except TemplateRenderError:
            text = ""
    return {
        "ok": True,
        "family": spec.slug,
        "template": spec.template,
        "vendored": bool(text),
        "chars": len(text),
        "source": "brain/model_hub/templates/%s.jinja" % spec.template if text else "",
        "fallback": spec.slug == "deepseek_v32",
        "tokenizer_wins_at_runtime": True,
    }


def list_templates() -> dict[str, Any]:
    return {
        "ok": True,
        "templates": {
            spec.slug: template_info(spec.slug)["vendored"] for spec in catalog.FAMILIES
            if spec.template
        },
        "directory": str(_TEMPLATE_DIR),
    }
