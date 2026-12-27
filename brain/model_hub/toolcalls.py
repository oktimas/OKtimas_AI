"""Tool-call dialects used by the 20 integrated model families.

Every parser is deterministic, offline and returns normalised `ToolCall`
objects. Unknown text returns an empty list; malformed JSON raises
`ToolCallError` only when `strict=True`.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, asdict
from typing import Any, Iterable, Mapping, Sequence


class ToolCallError(Exception):
    """A tool-call block was present but could not be decoded."""


@dataclass
class ToolCall:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    call_id: str = ""
    raw: str = ""
    dialect: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def _decode_json(text: str) -> Any:
    text = (text or "").strip()
    if not text:
        raise ToolCallError("empty JSON")
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    decoder = json.JSONDecoder()
    for index, char in enumerate(text):
        if char in "{[":
            try:
                value, _ = decoder.raw_decode(text[index:])
                return value
            except json.JSONDecodeError:
                continue
    raise ToolCallError("no decodable JSON found")


def _as_args(value: Any) -> dict[str, Any]:
    if isinstance(value, Mapping):
        return dict(value)
    if isinstance(value, str):
        try:
            decoded = _decode_json(value)
            if isinstance(decoded, Mapping):
                return dict(decoded)
        except ToolCallError:
            return {"value": value}
    return {"value": value}


def _coerce_scalar(text: str) -> Any:
    raw = (text or "").strip()
    if not raw:
        return ""
    try:
        return _decode_json(raw)
    except ToolCallError:
        return raw


def _blocks(text: str, start: str, end: str) -> list[str]:
    out, pos = [], 0
    while True:
        i = text.find(start, pos)
        if i < 0:
            return out
        j = text.find(end, i + len(start))
        if j < 0:
            out.append(text[i + len(start):])
            return out
        out.append(text[i + len(start):j])
        pos = j + len(end)


def _calls_from_json_objects(objects: Iterable[Any], dialect: str,
                             raw: str = "") -> list[ToolCall]:
    calls = []
    for index, obj in enumerate(objects):
        if not isinstance(obj, Mapping):
            continue
        fn = obj.get("function") if isinstance(obj.get("function"), Mapping) else obj
        name = fn.get("name") or fn.get("tool") or fn.get("tool_name") or ""
        args = fn.get("arguments", fn.get("parameters", fn.get("args", {})))
        if not name:
            continue
        calls.append(ToolCall(
            name=str(name), arguments=_as_args(args),
            call_id=str(obj.get("id") or obj.get("call_id") or ""),
            raw=raw, dialect=dialect,
        ))
    return calls


def parse_qwen_json(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for block in _blocks(text, "<tool_call>", "</tool_call>"):
        try:
            decoded = _decode_json(block)
        except ToolCallError:
            if strict:
                raise
            continue
        objects = decoded if isinstance(decoded, list) else [decoded]
        calls.extend(_calls_from_json_objects(objects, "qwen_json", block))
    return calls


def parse_qwen_coder_xml(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for block in _blocks(text, "<tool_call>", "</tool_call>"):
        for match in re.finditer(r"<function=([^>\s]+)>(.*?)</function>", block, re.S):
            name, body = match.group(1).strip(), match.group(2)
            args: dict[str, Any] = {}
            for pm in re.finditer(r"<parameter=([^>\s]+)>(.*?)</parameter>", body, re.S):
                args[pm.group(1).strip()] = _coerce_scalar(pm.group(2))
            calls.append(ToolCall(name=name, arguments=args, raw=block,
                                  dialect="qwen_coder_xml"))
    if strict and "<tool_call>" in text and not calls:
        raise ToolCallError("Qwen3-Coder tool block did not match")
    return calls


def parse_glm_xml(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for block in _blocks(text, "<tool_call>", "</tool_call>"):
        match = re.match(r"\s*([^\s<]+)\s*(.*)", block, re.S)
        if not match:
            if strict:
                raise ToolCallError("GLM tool block has no function name")
            continue
        name, body = match.group(1).strip(), match.group(2)
        args: dict[str, Any] = {}
        keys = re.findall(r"<arg_key>(.*?)</arg_key>", body, re.S)
        vals = re.findall(r"<arg_value>(.*?)</arg_value>", body, re.S)
        for key, value in zip(keys, vals):
            args[key.strip()] = _coerce_scalar(value)
        calls.append(ToolCall(name=name, arguments=args, raw=block, dialect="glm_xml"))
    return calls


def parse_kimi(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    pattern = re.compile(
        r"<\|tool_call_begin\|>(.*?)<\|tool_call_argument_begin\|>(.*?)<\|tool_call_end\|>",
        re.S,
    )
    for match in pattern.finditer(text):
        ident, payload = match.group(1).strip(), match.group(2).strip()
        name = ident.split(":")[0].strip()
        if name.startswith("functions."):
            name = name[len("functions."):]
        try:
            args = _as_args(_decode_json(payload))
        except ToolCallError:
            if strict:
                raise
            continue
        calls.append(ToolCall(name=name, arguments=args, call_id=ident, raw=match.group(0),
                              dialect="kimi"))
    return calls


def parse_minimax(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for block in _blocks(text, "<minimax:tool_call>", "</minimax:tool_call>"):
        for match in re.finditer(r'<invoke\s+name="([^"]+)"\s*>(.*?)</invoke>', block, re.S):
            name, body = match.group(1), match.group(2)
            args: dict[str, Any] = {}
            for pm in re.finditer(
                r'<parameter\s+name="([^"]+)"\s*>(.*?)</parameter>', body, re.S
            ):
                args[pm.group(1)] = _coerce_scalar(pm.group(2))
            calls.append(ToolCall(name=name, arguments=args, raw=block, dialect="minimax"))
    if strict and "minimax:tool_call" in text and not calls:
        raise ToolCallError("MiniMax tool block did not match")
    return calls


def parse_mistral(text: str, strict: bool = False) -> list[ToolCall]:
    marker = "[TOOL_CALLS]"
    index = text.find(marker)
    if index < 0:
        return []
    payload = text[index + len(marker):].strip()
    try:
        decoded = _decode_json(payload)
    except ToolCallError:
        if strict:
            raise
        return []
    objects = decoded if isinstance(decoded, list) else [decoded]
    return _calls_from_json_objects(objects, "mistral", payload)


def parse_granite(text: str, strict: bool = False) -> list[ToolCall]:
    marker = "<|tool_call|>"
    index = text.find(marker)
    if index < 0:
        return []
    payload = text[index + len(marker):]
    end = payload.find("<|/tool_call|>")
    if end >= 0:
        payload = payload[:end]
    try:
        decoded = _decode_json(payload)
    except ToolCallError:
        if strict:
            raise
        return []
    objects = decoded if isinstance(decoded, list) else [decoded]
    return _calls_from_json_objects(objects, "granite", payload)


def parse_hermes(text: str, strict: bool = False) -> list[ToolCall]:
    calls = parse_qwen_json(text, strict=strict)
    for call in calls:
        call.dialect = "hermes"
    return calls


def parse_xlam(text: str, strict: bool = False) -> list[ToolCall]:
    calls = parse_qwen_json(text, strict=strict)
    for call in calls:
        call.dialect = "xlam"
    return calls


def parse_harmony(text: str, strict: bool = False) -> list[ToolCall]:
    """Parse Harmony tool calls and return calls; text channels are ignored."""
    calls = []
    pattern = re.compile(
        r"<\|channel\|>([a-z_]+)(?:\s+to=([^\s<]+))?"
        r"(?:<\|constrain\|>([a-z]+))?<\|message\|>(.*?)(?=<\|call\|>|<\|end\|>|<\|return\|>|$)",
        re.S,
    )
    for match in pattern.finditer(text or ""):
        channel, target, _constrain, body = match.groups()
        if channel != "commentary" or not target:
            continue
        name = target
        if name.startswith("functions."):
            name = name[len("functions."):]
        try:
            args = _as_args(_decode_json(body))
        except ToolCallError:
            if strict:
                raise
            continue
        calls.append(ToolCall(name=name, arguments=args, raw=match.group(0),
                              dialect="harmony"))
    return calls


def parse_deepseek(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for block in _blocks(text, '<|tool▁calls▁begin|>', '<|tool▁calls▁end|>'):
        for match in re.finditer(
            re.escape('<|tool▁call▁begin|>') + r"(.*?)" + re.escape('<|tool▁call▁end|>'), block, re.S
        ):
            body = match.group(1)
            if 'function▁sep▁|>' not in body:
                continue
            rest = body.split('function▁sep▁|>', 1)[1].strip()
            name, _, payload = rest.partition("\n")
            name = name.strip()
            payload = payload.strip()
            if not name:
                if strict:
                    raise ToolCallError("DeepSeek tool call has no function name")
                continue
            fence = re.search(r"```(?:json)?\s*(.*?)```", payload, re.S)
            if fence:
                payload = fence.group(1).strip()
            try:
                args = _as_args(_decode_json(payload))
            except ToolCallError:
                if strict:
                    raise
                continue
            calls.append(ToolCall(name=name, arguments=args, raw=match.group(0),
                                  dialect="deepseek"))
    return calls


def parse_molmo_points(text: str, strict: bool = False) -> list[ToolCall]:
    calls = []
    for match in re.finditer(r"<point\s+([^>]+?)/?>", text or "", re.S):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', match.group(1)))
        if "x" not in attrs or "y" not in attrs:
            continue
        args = {"x": _coerce_scalar(attrs.get("x", "")),
                "y": _coerce_scalar(attrs.get("y", ""))}
        if attrs.get("alt"):
            args["alt"] = attrs["alt"]
        calls.append(ToolCall(name="point", arguments=args, raw=match.group(0),
                              dialect="molmo_points"))
    return calls


_PARSERS = {
    "qwen_json": parse_qwen_json,
    "chatml_json": parse_qwen_json,
    "qwen_coder_xml": parse_qwen_coder_xml,
    "glm_xml": parse_glm_xml,
    "kimi": parse_kimi,
    "minimax": parse_minimax,
    "mistral": parse_mistral,
    "granite": parse_granite,
    "hermes": parse_hermes,
    "xlam": parse_xlam,
    "harmony": parse_harmony,
    "deepseek": parse_deepseek,
    "molmo_points": parse_molmo_points,
}


def parse(text: str, dialect: str, strict: bool = False) -> list[ToolCall]:
    key = (dialect or "").strip().lower()
    parser = _PARSERS.get(key)
    if parser is None:
        raise ToolCallError("unknown tool dialect: %s" % dialect)
    return parser(text, strict=strict)


def parse_any(text: str, strict: bool = False) -> dict[str, Any]:
    """Try every dialect and return the first non-empty parse with provenance."""
    for dialect, parser in _PARSERS.items():
        try:
            calls = parser(text, strict=False)
        except Exception:  # noqa: BLE001
            continue
        if calls:
            return {"ok": True, "dialect": dialect,
                    "calls": [c.to_dict() for c in calls]}
    if strict:
        raise ToolCallError("no known tool-call dialect matched")
    return {"ok": False, "dialect": "", "calls": []}


def format_calls(calls: Sequence[ToolCall | Mapping[str, Any]], dialect: str) -> str:
    """Render assistant tool calls in the family's native syntax."""
    normalised = []
    for call in calls:
        if isinstance(call, ToolCall):
            normalised.append(call)
        else:
            normalised.append(ToolCall(
                name=str(call.get("name", "")),
                arguments=_as_args(call.get("arguments", {})),
                call_id=str(call.get("id", "")),
            ))
    key = (dialect or "").strip().lower()
    if key in ("qwen_json", "chatml_json", "hermes", "xlam"):
        payload = [{"name": c.name, "arguments": c.arguments} for c in normalised]
        return "<tool_call>\n" + json.dumps(payload[0] if len(payload) == 1 else payload,
                                            ensure_ascii=False) + "\n</tool_call>"
    if key == "qwen_coder_xml":
        out = []
        for call in normalised:
            body = "".join("<parameter=%s>\n%s\n</parameter>" % (
                k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
            ) for k, v in call.arguments.items())
            out.append("<tool_call>\n<function=%s>\n%s\n</function>\n</tool_call>"
                       % (call.name, body))
        return "\n".join(out)
    if key == "glm_xml":
        out = []
        for call in normalised:
            body = "".join("<arg_key>%s</arg_key><arg_value>%s</arg_value>" % (
                k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
            ) for k, v in call.arguments.items())
            out.append("<tool_call>%s\n%s</tool_call>" % (call.name, body))
        return "\n".join(out)
    if key == "kimi":
        return "".join(
            "<|tool_calls_section_begin|><|tool_call_begin|>functions.%s:%d"
            "<|tool_call_argument_begin|>%s<|tool_call_end|><|tool_calls_section_end|>"
            % (c.name, i, json.dumps(c.arguments, ensure_ascii=False))
            for i, c in enumerate(normalised)
        )
    if key == "minimax":
        body = "".join(
            '<invoke name="%s">%s</invoke>' % (
                c.name,
                "".join('<parameter name="%s">%s</parameter>' % (
                    k, v if isinstance(v, str) else json.dumps(v, ensure_ascii=False)
                ) for k, v in c.arguments.items()),
            ) for c in normalised
        )
        return "<minimax:tool_call>%s</minimax:tool_call>" % body
    if key == "mistral":
        payload = [{"name": c.name, "arguments": c.arguments,
                    "id": c.call_id or ("call%05d" % i)}
                   for i, c in enumerate(normalised)]
        return "[TOOL_CALLS] " + json.dumps(payload, ensure_ascii=False)
    if key == "granite":
        payload = [{"name": c.name, "arguments": c.arguments} for c in normalised]
        return "<|tool_call|>" + json.dumps(payload, ensure_ascii=False)
    if key == "harmony":
        return "".join(
            "<|channel|>commentary to=functions.%s<|constrain|>json<|message|>%s<|call|>"
            % (c.name, json.dumps(c.arguments, ensure_ascii=False))
            for c in normalised
        )
    if key == "deepseek":
        body = "".join(
            '<|tool▁call▁begin|>' + 'function▁sep▁|>' + "%s\n```json\n%s\n```" % (
                c.name, json.dumps(c.arguments, ensure_ascii=False, indent=2)
            ) + '<|tool▁call▁end|>'
            for c in normalised
        )
        return '<|tool▁calls▁begin|>' + body + '<|tool▁calls▁end|>'
    if key == "molmo_points":
        return "".join('<point x="%s" y="%s" alt="%s">' % (
            c.arguments.get("x", ""), c.arguments.get("y", ""),
            c.arguments.get("alt", "")) for c in normalised)
    raise ToolCallError("unknown tool dialect: %s" % dialect)


def validate(calls: Sequence[ToolCall], tools: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Check tool names and required parameters; full JSON-Schema when available."""
    by_name = {}
    for tool in tools or []:
        fn = tool.get("function") if isinstance(tool, Mapping) else None
        if isinstance(fn, Mapping):
            by_name[str(fn.get("name", ""))] = fn
        elif isinstance(tool, Mapping):
            by_name[str(tool.get("name", ""))] = tool
    problems = []
    for call in calls:
        fn = by_name.get(call.name)
        if fn is None:
            problems.append({"call": call.name, "error": "unknown tool"})
            continue
        schema = fn.get("parameters") or {}
        required = schema.get("required") or []
        missing = [key for key in required if key not in call.arguments]
        if missing:
            problems.append({"call": call.name, "error": "missing required",
                             "missing": missing})
            continue
        try:
            import jsonschema
            jsonschema.validate(call.arguments, schema)
        except ImportError:
            pass
        except Exception as exc:  # noqa: BLE001
            problems.append({"call": call.name, "error": "schema: %s" % str(exc)[:160]})
    return {"ok": not problems, "checked": len(calls), "problems": problems}
