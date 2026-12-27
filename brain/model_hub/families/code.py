"""Coding-family adapters: Qwen3-Coder and IBM Granite Code.

Adds real coding primitives on top of the shared LLM adapter:
* fill-in-the-middle prompt builders with the family's native FIM tokens;
* a deterministic repo-context packer (paths + symbols, budgeted);
* coding-task prompt construction and tool-call parsing.
"""
from __future__ import annotations

import re
from typing import Any, Mapping, Sequence

from .. import catalog, templates
from . import llm
from ._common import as_json, as_messages, as_tools, fail, ok, text_of

CODE_SLUGS = ("qwen3_coder", "granite_code")

_FIM = {
    "qwen3_coder": ("<|fim_prefix|>", "<|fim_suffix|>", "<|fim_middle|>",
                    "<|repo_name|>", "<|file_sep|>"),
    "granite_code": ("<fim_prefix>", "<fim_suffix>", "<fim_middle>", "", ""),
}

_SYMBOL_PATTERNS = (
    re.compile(r"^\s*(?:async\s+)?def\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*class\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*(?:export\s+)?(?:const|let|var)\s+([A-Za-z_]\w*)\s*=", re.M),
    re.compile(r"^\s*func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*(?:pub\s+)?fn\s+([A-Za-z_]\w*)", re.M),
    re.compile(r"^\s*(?:public|private|protected)?\s*(?:static\s+)?(?:class|interface)\s+([A-Za-z_]\w*)", re.M),
)


def fim(prefix: str, suffix: str, slug: str = "qwen3_coder",
        file_path: str = "", repo: str = "") -> dict[str, Any]:
    spec = catalog.get(slug)
    if slug not in _FIM:
        raise ValueError("FIM is available for: " + ", ".join(_FIM))
    p_tok, s_tok, m_tok, repo_tok, sep_tok = _FIM[slug]
    head = ""
    if repo_tok and repo:
        head += repo_tok + repo
    if sep_tok and file_path:
        head += sep_tok + file_path
    text = head + p_tok + (prefix or "") + s_tok + (suffix or "") + m_tok
    return ok(family=spec.slug, format="fim", text=text, chars=len(text),
              tokens=_FIM[slug], file_path=file_path, repo=repo)


def _files(value: Any) -> dict[str, str]:
    data = as_json(value, {})
    if isinstance(data, Mapping):
        return {str(k): str(v) for k, v in data.items()}
    if isinstance(data, list):
        out = {}
        for item in data:
            if isinstance(item, Mapping):
                path = str(item.get("path") or item.get("name") or "")
                if path:
                    out[path] = str(item.get("content") or item.get("text") or "")
        return out
    raise ValueError("files must be a JSON object or list of {path, content}")


def repo_context(files: Any, max_chars: int = 6000, include_body: bool = False) -> dict[str, Any]:
    mapping = _files(files)
    budget = max(500, min(int(max_chars), 60000))
    chunks, skipped = [], []
    used = 0
    for path in sorted(mapping):
        content = mapping[path]
        symbols = []
        for pattern in _SYMBOL_PATTERNS:
            symbols.extend(pattern.findall(content))
        seen = []
        for symbol in symbols:
            if symbol not in seen:
                seen.append(symbol)
        header = "## %s (%d chars)" % (path, len(content))
        if seen:
            header += "\n symbols: " + ", ".join(seen[:40])
        body = ""
        if include_body:
            body = "\n" + content[: max(0, budget // max(1, len(mapping)))]
        block = header + body
        if used + len(block) > budget:
            skipped.append(path)
            continue
        chunks.append(block)
        used += len(block)
    return ok(files=len(mapping), included=len(chunks), skipped=skipped,
              chars=used, context="\n\n".join(chunks))


def task(goal: str, files: Any = None, slug: str = "qwen3_coder",
         tests: str = "", language: str = "") -> dict[str, Any]:
    spec = catalog.get(slug)
    context = ""
    if files:
        packed = repo_context(files)
        context = "\n\nRepository context:\n" + packed["context"]
    system = (
        "You are OKTIMAS, a senior software engineer. Work in small, verified "
        "steps. Preserve existing behaviour, follow the repository style, and "
        "return a unified diff or exact search/replace blocks. Never invent "
        "test results."
    )
    user = "Task: %s\n" % (goal or "").strip()
    if language:
        user += "Language: %s\n" % language
    if tests:
        user += "Acceptance tests:\n%s\n" % tests
    user += context
    rendered = templates.render(
        slug, [{"role": "system", "content": system},
               {"role": "user", "content": user}],
        add_generation_prompt=True)
    rendered["goal"] = goal
    rendered["repo_files"] = len(_files(files)) if files else 0
    return rendered


def dispatch(slug: str, op: str = "info", text: str = "", messages: Any = None,
             tools: Any = None, model_id: str = "", max_new_tokens: int = 512,
             device: str = "auto", enable_thinking: bool | None = None,
             confirm: str = "", remember: bool = False, strict: bool = False,
             prefix: str = "", suffix: str = "", file_path: str = "",
             repo: str = "", files: Any = None, goal: str = "",
             tests: str = "", language: str = "", max_chars: int = 6000,
             include_body: bool = False, **extra: Any) -> dict[str, Any]:
    operation = (op or "info").strip().lower()
    try:
        if operation in ("fim", "fill", "completion"):
            return fim(prefix, suffix, slug, file_path=file_path, repo=repo)
        if operation in ("repo", "context", "repomap", "repo_map"):
            return repo_context(files, max_chars=max_chars, include_body=include_body)
        if operation in ("task", "code_task", "edit"):
            return task(goal or text, files, slug, tests=tests, language=language)
        return llm.dispatch(
            slug, op=op, text=text, messages=messages, tools=tools,
            model_id=model_id, max_new_tokens=max_new_tokens, device=device,
            enable_thinking=enable_thinking, confirm=confirm, remember=remember,
            strict=strict)
    except Exception as exc:  # noqa: BLE001
        return fail("%s: %s" % (type(exc).__name__, exc), family=slug, op=operation)


def tool_code_family(slug: str, op: str = "info", text: str = "", messages: Any = None,
                     tools: Any = None, model_id: str = "", max_new_tokens: int = 512,
                     device: str = "auto", enable_thinking: bool | None = None,
                     confirm: str = "", remember: bool = False, strict: bool = False,
                     prefix: str = "", suffix: str = "", file_path: str = "",
                     repo: str = "", files: Any = None, goal: str = "",
                     tests: str = "", language: str = "", max_chars: int = 6000,
                     include_body: bool = False) -> dict[str, Any]:
    return dispatch(slug, op=op, text=text, messages=messages, tools=tools,
                    model_id=model_id, max_new_tokens=max_new_tokens, device=device,
                    enable_thinking=enable_thinking, confirm=confirm,
                    remember=remember, strict=strict, prefix=prefix, suffix=suffix,
                    file_path=file_path, repo=repo, files=files, goal=goal,
                    tests=tests, language=language, max_chars=max_chars,
                    include_body=include_body)
