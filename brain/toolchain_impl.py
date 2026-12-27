"""Toolchain / code-intelligence / code-quality implementations (house code).

These are the *real* ops behind the user batch #221-#330 integrations:
developer toolchains (Starship, mise, asdf, Nix, pixi, pnpm, esbuild, Bazel,
Turborepo…), code intelligence (tree-sitter, ast-grep, LSP servers, ctags,
SCIP, Zoekt…), code quality (Semgrep, Pylint, Black, ESLint, ShellCheck,
clippy…), dependency graphs (deptry, madge, knip, cloc, tokei, scc) and
version-control/release automation (lazygit, GitPython, git-cliff, semantic-
release, Renovate, Dependabot, reviewdog…).

Design rules (same as brain/domain_impl.py):
  * deterministic, no network, no model call, standard library only;
  * every function validates its input and returns a dict with useful numbers;
  * nothing is a placeholder — each result is computed from the given data.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from brain import repo_bridge as rb

# =========================================================================== #
# small shared helpers
# =========================================================================== #
def _as_list(value: Any) -> List[Any]:
    """Accept a list, a tuple, a JSON string or a single item -> list."""
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _text_of(block: Any) -> str:
    if isinstance(block, dict):
        return str(block.get("text") or block.get("content") or block.get("code") or "")
    return str(block or "")


def _norm_version(text: Any) -> Optional[Tuple[int, ...]]:
    """'3.12.1' / 'v20' / '1.2' -> numeric tuple (None when unparseable)."""
    m = re.search(r"(\d+(?:\.\d+)*)", rb.clean(text, 40))
    if not m:
        return None
    return tuple(int(p) for p in m.group(1).split("."))


def _cmp(a: Tuple[int, ...], b: Tuple[int, ...]) -> int:
    width = max(len(a), len(b))
    a2 = a + (0,) * (width - len(a))
    b2 = b + (0,) * (width - len(b))
    return (a2 > b2) - (a2 < b2)


def _fmt(v: Optional[Tuple[int, ...]]) -> str:
    return "" if v is None else ".".join(str(p) for p in v)


_BRANCH_WORDS = ("if", "elif", "else", "for", "while", "except", "case", "when",
                 "catch", "&&", "||", " and ", " or ", "?", "guard", "match")


# =========================================================================== #
# dev-toolchain domain
# =========================================================================== #
_KIND_ORDER = {
    "os-package-manager": 1, "package-manager": 1, "nix": 1, "homebrew": 1,
    "version-manager": 2, "runtime": 3, "language-package-manager": 4,
    "bundler": 5, "build-system": 6, "task-runner": 7, "hooks": 8,
    "prompt": 9, "shell-extension": 9, "history": 10,
}


def toolchain_plan(tools: Any, languages: Any = (), os_name: str = "") -> Dict[str, Any]:
    """Order a developer toolchain into safe activation steps and flag overlaps.

    `tools` entries: {"name": "mise", "kind": "version-manager", "manages": ["node"]}
    The order follows real shell semantics: system package managers first (so the
    binaries exist), then version managers (so the shims win on PATH), then
    project-level tools, then hooks/prompt.
    """
    entries = [t if isinstance(t, dict) else {"name": rb.clean(t, 80)} for t in _as_list(tools)]
    if not entries:
        return {"ok": False, "error": "tools list required",
                "example": [{"name": "mise", "kind": "version-manager", "manages": ["node"]}]}
    langs = [rb.clean(l, 40) for l in _as_list(languages) if rb.clean(l, 40)]
    steps: List[Dict[str, Any]] = []
    for entry in entries:
        name = rb.clean(entry.get("name") or entry.get("tool"), 80)
        if not name:
            continue
        kind = rb.clean(entry.get("kind") or "package-manager", 40).lower()
        managed = [rb.clean(m, 40).lower() for m in _as_list(entry.get("manages"))]
        steps.append({"order": _KIND_ORDER.get(kind, 5), "name": name, "kind": kind,
                      "manages": managed})
    steps.sort(key=lambda s: (s["order"], s["name"].lower()))
    for index, step in enumerate(steps, 1):
        step["step"] = index
    owners: Dict[str, List[str]] = {}
    for step in steps:
        for target in step["manages"]:
            owners.setdefault(target, []).append(step["name"])
    conflicts = [{"runtime": k, "managed_by": v, "risk": "two managers fight over PATH"}
                 for k, v in sorted(owners.items()) if len(v) > 1]
    covered = set(owners)
    uncovered = [l.lower() for l in langs if l.lower() not in covered]
    return {"ok": True, "tool_count": len(steps), "steps": steps,
            "activation_order": [s["name"] for s in steps],
            "shim_strategy": "single shim directory first on PATH; one owner per runtime",
            "conflicts": conflicts,
            "languages_uncovered": uncovered,
            "verdict": "clean" if not conflicts and not uncovered else "review conflicts",
            "os": rb.clean(os_name, 40) or "unspecified"}


_RANGE_RE = re.compile(r"^\s*(>=|<=|==|!=|>|<|~=|\^|=)?\s*v?([0-9][0-9.*xX]*)\s*$")


def _parse_constraint(text: str) -> Optional[Dict[str, Any]]:
    m = _RANGE_RE.match(rb.clean(text, 40))
    if not m:
        return None
    op = m.group(1) or "=="
    raw = m.group(2).replace("*", "").replace("x", "").replace("X", "").rstrip(".")
    version = _norm_version(raw)
    if version is None:
        return None
    if op == "~=":                      # ~=1.4.2 -> >=1.4.2, <1.5
        upper = version[:2] + (version[1] + 1,) if len(version) >= 2 else (version[0] + 1,)
        return {"low": version, "low_inc": True, "high": upper, "high_inc": False}
    if op == "^":                       # ^1.2.3 -> >=1.2.3, <2
        return {"low": version, "low_inc": True,
                "high": (version[0] + 1,) if version[0] else (1,), "high_inc": False}
    if op in (">=", ">"):
        return {"low": version, "low_inc": op == ">=", "high": None, "high_inc": True}
    if op in ("<=", "<"):
        return {"low": None, "low_inc": True, "high": version, "high_inc": op == "<="}
    if op == "!=":
        return {"low": None, "low_inc": True, "high": None, "high_inc": True,
                "exclude": version}
    return {"low": version, "low_inc": True, "high": version, "high_inc": True}


def version_resolve(constraints: Any) -> Dict[str, Any]:
    """Intersect version constraints per runtime; report the real conflict when empty.

    `constraints`: {"node": [">=18", "<22"], "python": ["~=3.12"]}
    """
    table = constraints if isinstance(constraints, dict) else {}
    if not table:
        return {"ok": False, "error": "constraints dict required",
                "example": {"node": [">=18", "<22"]}}
    resolved: Dict[str, Any] = {}
    conflicts: List[Dict[str, Any]] = []
    for runtime, raw in table.items():
        parsed = [p for p in (_parse_constraint(c) for c in _as_list(raw)) if p]
        if not parsed:
            conflicts.append({"runtime": runtime, "reason": "no parseable constraint",
                              "given": _as_list(raw)})
            continue
        low, low_inc, high, high_inc = None, True, None, True
        excluded: List[Tuple[int, ...]] = []
        for item in parsed:
            if item.get("low") is not None:
                if low is None or _cmp(item["low"], low) > 0:
                    low, low_inc = item["low"], item["low_inc"]
                elif _cmp(item["low"], low) == 0:
                    low_inc = low_inc and item["low_inc"]
            if item.get("high") is not None:
                if high is None or _cmp(item["high"], high) < 0:
                    high, high_inc = item["high"], item["high_inc"]
                elif _cmp(item["high"], high) == 0:
                    high_inc = high_inc and item["high_inc"]
            if item.get("exclude"):
                excluded.append(item["exclude"])
        empty = False
        if low is not None and high is not None:
            order = _cmp(low, high)
            if order > 0 or (order == 0 and not (low_inc and high_inc)):
                empty = True
        pin = None
        if not empty:
            if low is not None and low == high:
                pin = _fmt(low)
            elif low is not None:
                pin = _fmt(low)
        if empty:
            conflicts.append({"runtime": runtime, "reason": "constraint set is empty",
                              "low": _fmt(low), "high": _fmt(high),
                              "given": [rb.clean(c, 40) for c in _as_list(raw)]})
            continue
        resolved[runtime] = {
            "low": _fmt(low) or None, "low_inclusive": low_inc,
            "high": _fmt(high) or None, "high_inclusive": high_inc,
            "excluded": [_fmt(e) for e in excluded],
            "suggested_pin": pin,
            "range": "%s%s .. %s%s" % ("(" if low_inc else "[", _fmt(low) or "-inf",
                                       _fmt(high) or "+inf", ")" if high_inc else "]"),
        }
    return {"ok": not conflicts, "runtimes": len(resolved), "resolved": resolved,
            "conflicts": conflicts,
            "verdict": "resolvable" if not conflicts else "unsatisfiable — pin manually"}


def env_matrix(envs: Any, axes: Any = ()) -> Dict[str, Any]:
    """Cartesian environment matrix (like tox/nox) with a hard size cap."""
    names = [rb.clean(e if not isinstance(e, dict) else e.get("name"), 60)
             for e in _as_list(envs)]
    names = [n for n in names if n]
    axis_table = axes if isinstance(axes, dict) else {}
    if not names and not axis_table:
        return {"ok": False, "error": "envs list or axes dict required",
                "example": {"envs": ["test", "lint"], "axes": {"python": ["3.11", "3.12"]}}}
    if axis_table:
        combos: List[Dict[str, str]] = [{}]
        for key, values in axis_table.items():
            values = [rb.clean(v, 40) for v in _as_list(values)] or [""]
            combos = [dict(base, **{rb.clean(key, 40): v}) for base in combos for v in values]
    else:
        combos = [{}]
    rows = []
    for name in (names or ["default"]):
        for combo in combos:
            label = "-".join([name] + [combo[k] for k in sorted(combo)])
            rows.append({"env": name, "label": label, "axes": combo})
    cap = 128
    truncated = len(rows) > cap
    rows = rows[:cap]
    seen = set()
    unique = []
    for row in rows:
        if row["label"] in seen:
            continue
        seen.add(row["label"])
        unique.append(row)
    return {"ok": True, "environments": len(unique), "axes": sorted(axis_table),
            "matrix": unique, "truncated": truncated,
            "note": "run each row in its own isolated env; one axis value per run"}


_HOOK_STAGE_ORDER = {"pre-commit": 1, "commit-msg": 2, "pre-push": 3, "post-commit": 4,
                     "post-merge": 5, "pre-rebase": 6, "manual": 7}


def hook_plan(hooks: Any) -> Dict[str, Any]:
    """Order git hooks, split slow ones out, and compute serial vs parallel time."""
    entries = [h if isinstance(h, dict) else {"name": rb.clean(h, 60)} for h in _as_list(hooks)]
    if not entries:
        return {"ok": False, "error": "hooks list required",
                "example": [{"name": "ruff", "stage": "pre-commit", "duration_ms": 180}]}
    plan = []
    for entry in entries:
        name = rb.clean(entry.get("name") or entry.get("id"), 60)
        if not name:
            continue
        stage = rb.clean(entry.get("stage") or "pre-commit", 30).lower()
        try:
            duration = int(float(entry.get("duration_ms") or 0))
        except Exception:
            duration = 0
        plan.append({"name": name, "stage": stage,
                     "order": _HOOK_STAGE_ORDER.get(stage, 7),
                     "duration_ms": duration,
                     "always_run": bool(entry.get("always_run")),
                     "files": [rb.clean(f, 200) for f in _as_list(entry.get("files"))]})
    plan.sort(key=lambda h: (h["order"], h["name"].lower()))
    seen = set()
    deduped = []
    for hook in plan:
        key = (hook["name"], hook["stage"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(hook)
    for index, hook in enumerate(deduped, 1):
        hook["step"] = index
        hook["slow"] = hook["duration_ms"] > 500
    serial = sum(h["duration_ms"] for h in deduped)
    parallel = 0
    for stage in sorted({h["stage"] for h in deduped}, key=lambda s: _HOOK_STAGE_ORDER.get(s, 7)):
        parallel += max([h["duration_ms"] for h in deduped if h["stage"] == stage] or [0])
    return {"ok": True, "hooks": len(deduped), "plan": deduped,
            "serial_ms": serial, "parallel_ms": parallel,
            "saved_ms": max(0, serial - parallel),
            "slow_hooks": [h["name"] for h in deduped if h["slow"]],
            "verdict": "fast" if serial <= 2000 else "move slow checks to pre-push"}


def build_cache_plan(targets: Any, changed: Any = ()) -> Dict[str, Any]:
    """Bazel/Buck2/Turborepo/Nx style: what must rebuild, and with which cache key."""
    entries = []
    for target in _as_list(targets):
        if not isinstance(target, dict):
            continue
        name = rb.clean(target.get("name") or target.get("id"), 80)
        if not name:
            continue
        entries.append({"name": name,
                        "deps": [rb.clean(d, 80) for d in _as_list(target.get("deps"))],
                        "inputs": [rb.clean(i, 200) for i in _as_list(target.get("inputs"))]})
    if not entries:
        return {"ok": False, "error": "targets list required",
                "example": [{"name": "web", "deps": ["ui"], "inputs": ["web/main.ts"]}]}
    by_name = {t["name"]: t for t in entries}
    changed_files = [rb.clean(c, 200) for c in _as_list(changed) if rb.clean(c, 200)]
    seeds = {t["name"] for t in entries
             if any(c in t["inputs"] or any(c.endswith(t["name"]) for c in changed_files)
                    for c in changed_files)}
    if not changed_files:
        seeds = set(by_name)                    # cold cache: everything rebuilds
    dependents: Dict[str, List[str]] = {}
    for target in entries:
        for dep in target["deps"]:
            dependents.setdefault(dep, []).append(target["name"])
    affected = set(seeds)
    frontier = list(seeds)
    while frontier:
        current = frontier.pop()
        for parent in dependents.get(current, []):
            if parent not in affected:
                affected.add(parent)
                frontier.append(parent)
    keys: Dict[str, str] = {}
    for target in entries:
        signature = "|".join(sorted(target["inputs"]) + sorted(target["deps"]))
        keys[target["name"]] = hashlib.sha256(signature.encode("utf-8")).hexdigest()[:16]
    depth: Dict[str, int] = {}

    def _depth(name: str, seen: Tuple[str, ...] = ()) -> int:
        if name in depth:
            return depth[name]
        if name in seen:
            return 0
        deps = by_name.get(name, {}).get("deps", [])
        value = 0 if not deps else 1 + max(_depth(d, seen + (name,)) for d in deps)
        depth[name] = value
        return value

    for target in entries:
        _depth(target["name"])
    waves: Dict[int, List[str]] = {}
    for name in sorted(affected):
        waves.setdefault(depth.get(name, 0), []).append(name)
    return {"ok": True, "targets": len(entries), "changed_inputs": len(changed_files),
            "affected": sorted(affected), "affected_count": len(affected),
            "skipped": sorted(set(by_name) - affected),
            "cache_keys": {k: keys[k] for k in sorted(keys)},
            "parallel_waves": [waves[k] for k in sorted(waves)],
            "hits_possible": len(by_name) - len(affected),
            "verdict": "incremental" if changed_files else "cold build"}


# =========================================================================== #
# code-intelligence domain
# =========================================================================== #
_DEF_PATTERNS = {
    "python": [("class", re.compile(r"^(\s*)class\s+([A-Za-z_]\w*)")),
               ("function", re.compile(r"^(\s*)(?:async\s+)?def\s+([A-Za-z_]\w*)")),
               ("variable", re.compile(r"^([A-Za-z_]\w*)\s*(?::[^=]+)?="))],
    "javascript": [("function", re.compile(r"^(\s*)(?:export\s+)?(?:async\s+)?function\s+([A-Za-z_$][\w$]*)")),
                   ("class", re.compile(r"^(\s*)(?:export\s+)?class\s+([A-Za-z_$][\w$]*)")),
                   ("variable", re.compile(r"^(\s*)(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)")),
                   ("method", re.compile(r"^(\s+)(?:async\s+)?([A-Za-z_$][\w$]*)\s*\([^)]*\)\s*\{")),
                   ("type", re.compile(r"^(\s*)(?:export\s+)?(?:type|interface)\s+([A-Za-z_$][\w$]*)"))],
    "go": [("function", re.compile(r"^(\s*)func\s+(?:\([^)]*\)\s*)?([A-Za-z_]\w*)")),
           ("type", re.compile(r"^(\s*)type\s+([A-Za-z_]\w*)")),
           ("variable", re.compile(r"^(\s*)var\s+([A-Za-z_]\w*)"))],
    "rust": [("function", re.compile(r"^(\s*)(?:pub\s+)?(?:async\s+)?fn\s+([A-Za-z_]\w*)")),
             ("struct", re.compile(r"^(\s*)(?:pub\s+)?struct\s+([A-Za-z_]\w*)")),
             ("enum", re.compile(r"^(\s*)(?:pub\s+)?enum\s+([A-Za-z_]\w*)")),
             ("trait", re.compile(r"^(\s*)(?:pub\s+)?trait\s+([A-Za-z_]\w*)")),
             ("constant", re.compile(r"^(\s*)(?:pub\s+)?const\s+([A-Za-z_]\w*)"))],
    "shell": [("function", re.compile(r"^(\s*)(?:function\s+)?([A-Za-z_][\w-]*)\s*\(\)\s*\{")),
              ("variable", re.compile(r"^(\s*)(?:export\s+)?([A-Za-z_][\w]*)="))],
}


def _guess_language(code: str) -> str:
    text = code[:4000]
    if re.search(r"^\s*(?:def|class)\s+\w+|^\s*from\s+\w+\s+import", text, re.M):
        return "python"
    if re.search(r"\bfunc\s+\w+\s*\(|\bpackage\s+\w+", text):
        return "go"
    if re.search(r"\bfn\s+\w+\s*\(|\blet\s+mut\b|->\s*\w+\s*\{", text):
        return "rust"
    if re.search(r"\b(?:const|let)\s+\w+\s*=|=>\s*\{|import\s+.*from\s+['\"]", text):
        return "javascript"
    if re.search(r"^#!.*\b(?:ba)?sh\b|\bfi\b\s*$", text, re.M):
        return "shell"
    return "python"


def symbol_index(code: Any, language: str = "") -> Dict[str, Any]:
    """Definition index (function/class/variable/…) with line numbers."""
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    lang = rb.clean(language, 20).lower() or _guess_language(text)
    if lang in ("js", "ts", "jsx", "tsx", "typescript"):
        lang = "javascript"
    if lang in ("bash", "sh", "zsh"):
        lang = "shell"
    patterns = _DEF_PATTERNS.get(lang, _DEF_PATTERNS["python"])
    symbols: List[Dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for kind, pattern in patterns:
            match = pattern.match(line)
            if not match:
                continue
            groups = match.groups()
            name = groups[-1]
            indent = len(groups[0] or "") if len(groups) > 1 else 0
            symbols.append({"name": name, "kind": kind, "line": lineno,
                            "indent": indent, "scope": "top" if indent == 0 else "nested"})
            break
    kinds: Dict[str, int] = {}
    for symbol in symbols:
        kinds[symbol["kind"]] = kinds.get(symbol["kind"], 0) + 1
    return {"ok": True, "language": lang, "symbols": symbols,
            "symbol_count": len(symbols), "by_kind": kinds,
            "top_level": sum(1 for s in symbols if s["scope"] == "top")}


def refs(code: Any, symbol: str) -> Dict[str, Any]:
    """Every reference of a symbol with line numbers and the definition line."""
    text = _text_of(code)
    target = rb.clean(symbol, 80)
    if not text.strip() or not target:
        return {"ok": False, "error": "code and symbol required"}
    pattern = re.compile(r"(?<![\w$])" + re.escape(target) + r"(?![\w$])")
    lines: List[Dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), 1):
        found = list(pattern.finditer(line))
        if not found:
            continue
        lines.append({"line": lineno, "count": len(found),
                      "is_definition": bool(re.match(
                          r"^\s*(?:async\s+)?(?:def|class|function|fn|struct|const|let|var|type)\b"
                          r".*\b" + re.escape(target) + r"\b", line)),
                      "excerpt": rb.clean(line, 160)})
    definitions = [row["line"] for row in lines if row["is_definition"]]
    usages = [row["line"] for row in lines if not row["is_definition"]]
    return {"ok": True, "symbol": target, "occurrences": len(lines),
            "defined_at": definitions, "used_at": usages,
            "references": lines,
            "verdict": "used" if usages else ("defined but never used" if definitions else "not found")}


_QUERY_TOKENS = {
    "def": (r"^\s*(?:async\s+)?def\s+(?P<name>\w+)", "python"),
    "func": (r"^\s*(?:pub\s+)?(?:async\s+)?fn\s+(?P<name>\w+)", "rust"),
    "class": (r"^\s*class\s+(?P<name>\w+)", "any"),
    "import": (r"^\s*(?:from\s+(?P<name>[\w.]+)\s+import|import\s+(?P<name>[\w.]+))", "any"),
    "call": (r"\b(?P<name>\w+)\s*\(", "any"),
    "assign": (r"^\s*(?P<name>\w+)\s*=", "any"),
    "return": (r"^\s*return\b", "any"),
}


def ast_query(code: Any, pattern: str) -> Dict[str, Any]:
    """Structural query over source: `def`, `class`, `call`, `import`, `assign`, `return`
    or a literal substring.  Captures are returned per match."""
    text = _text_of(code)
    query = rb.clean(pattern, 60)
    if not text.strip() or not query:
        return {"ok": False, "error": "code and pattern required",
                "supported": sorted(_QUERY_TOKENS) + ["<literal>"]}
    key = query.lower().strip()
    matches: List[Dict[str, Any]] = []
    if key in _QUERY_TOKENS:
        source, _lang = _QUERY_TOKENS[key]
        compiled = re.compile(source)
        for lineno, line in enumerate(text.splitlines(), 1):
            for match in compiled.finditer(line):
                captures = {k: v for k, v in match.groupdict().items() if v}
                matches.append({"line": lineno, "captures": captures,
                                "excerpt": rb.clean(line, 160)})
        kind = key
    else:
        literal = re.compile(re.escape(query))
        for lineno, line in enumerate(text.splitlines(), 1):
            found = list(literal.finditer(line))
            if found:
                matches.append({"line": lineno, "captures": {},
                                "count": len(found), "excerpt": rb.clean(line, 160)})
        kind = "literal"
    return {"ok": True, "query": query, "kind": kind, "matches": matches[:200],
            "match_count": len(matches),
            "files_hint": "pass one file at a time; loop over the repo yourself"}


def rewrite_plan(code: Any, rule: Any) -> Dict[str, Any]:
    """Dry-run structural rewrite: per-hunk before/after plus a safety verdict.

    `rule`: {"find": "...", "replace": "...", "regex": false, "max": 200}
    Nothing is written — the caller decides whether to apply `new_text`.
    """
    text = _text_of(code)
    spec = rule if isinstance(rule, dict) else {"find": rb.clean(rule, 200)}
    needle = spec.get("find") or spec.get("pattern") or ""
    replacement = spec.get("replace", "")
    if not text.strip() or not needle:
        return {"ok": False, "error": "code and rule.find required",
                "example": {"code": "x = 1", "rule": {"find": "x = 1", "replace": "x = 2"}}}
    flags = re.MULTILINE
    try:
        compiled = re.compile(str(needle), flags if spec.get("regex") else 0)
    except re.error as exc:
        return {"ok": False, "error": "bad pattern: %s" % exc}
    limit = max(1, min(int(spec.get("max") or 200), 2000))
    hunks: List[Dict[str, Any]] = []
    cursor = 0
    new_parts: List[str] = []
    for match in compiled.finditer(text):
        if len(hunks) >= limit:
            break
        line = text.count("\n", 0, match.start()) + 1
        hunks.append({"line": line, "before": rb.clean(match.group(0), 200),
                      "after": rb.clean(str(replacement), 200),
                      "start": match.start(), "end": match.end()})
        new_parts.append(text[cursor:match.start()])
        new_parts.append(str(replacement))
        cursor = match.end()
    new_parts.append(text[cursor:])
    new_text = "".join(new_parts)
    balanced = (new_text.count("(") == new_text.count(")")
                and new_text.count("{") == new_text.count("}")
                and new_text.count("[") == new_text.count("]"))
    return {"ok": True, "hunks": hunks, "changed": len(hunks),
            "new_text": new_text, "balanced_delimiters": balanced,
            "safe_to_apply": balanced and len(hunks) > 0,
            "note": "review every hunk; nothing was written"}


_LSP_SERVERS: Dict[str, Dict[str, Any]] = {
    "pyright": {"language": "python", "install": "npm i -g pyright",
                "caps": ["definition", "references", "hover", "rename", "diagnostics",
                         "completion", "workspaceSymbol", "callHierarchy", "typeDefinition"],
                "strengths": "fast, strict types, no runtime needed"},
    "basedpyright": {"language": "python", "install": "npm i -g basedpyright",
                     "caps": ["definition", "references", "hover", "rename", "diagnostics",
                              "completion", "inlayHints", "semanticTokens", "codeAction"],
                     "strengths": "pyright fork with stricter inference + inlay hints"},
    "rust-analyzer": {"language": "rust", "install": "rustup component add rust-analyzer",
                      "caps": ["definition", "references", "hover", "rename", "diagnostics",
                               "completion", "codeAction", "inlayHints", "semanticTokens",
                               "callHierarchy", "expandMacro"],
                      "strengths": "macro-aware, proc-macro expansion, best-in-class"},
    "gopls": {"language": "go", "install": "go install golang.org/x/tools/gopls@latest",
              "caps": ["definition", "references", "hover", "rename", "diagnostics",
                       "completion", "codeAction", "inlayHints", "semanticTokens",
                       "callHierarchy", "workspaceSymbol"],
              "strengths": "official Go server; go.mod aware"},
    "typescript-language-server": {"language": "typescript",
                                   "install": "npm i -g typescript-language-server typescript",
                                   "caps": ["definition", "references", "hover", "rename",
                                            "diagnostics", "completion", "codeAction",
                                            "workspaceSymbol", "callHierarchy"],
                                   "strengths": "project references + tsconfig aware"},
    "jdtls": {"language": "java", "install": "see eclipse.jdt.ls releases",
              "caps": ["definition", "references", "hover", "rename", "diagnostics",
                       "completion", "codeAction", "workspaceSymbol", "callHierarchy"],
              "strengths": "full Eclipse JDT; Maven/Gradle aware"},
    "pylsp": {"language": "python", "install": "pip install python-lsp-server",
              "caps": ["definition", "references", "hover", "rename", "diagnostics",
                       "completion", "formatting", "codeAction"],
              "strengths": "plugin ecosystem (jedi, rope, flake8, black)"},
    "clangd": {"language": "c/c++", "install": "apt install clangd",
               "caps": ["definition", "references", "hover", "rename", "diagnostics",
                        "completion", "codeAction", "inlayHints", "callHierarchy"],
               "strengths": "compile_commands.json aware"},
}


def lsp_capabilities(server: str) -> Dict[str, Any]:
    """Capability matrix + client config for a known language server."""
    key = rb.clean(server, 60).lower().replace("_", "-")
    alias = {"rust_analyzer": "rust-analyzer", "typescript": "typescript-language-server",
             "ts": "typescript-language-server", "jedi": "pylsp",
             "python-lsp-server": "pylsp", "eclipse-jdt-ls": "jdtls"}.get(key, key)
    entry = _LSP_SERVERS.get(alias)
    if not entry:
        return {"ok": False, "error": "unknown server %r" % rb.clean(server, 60),
                "known": sorted(_LSP_SERVERS)}
    return {"ok": True, "server": alias, "language": entry["language"],
            "capabilities": entry["caps"], "install": entry["install"],
            "strengths": entry["strengths"],
            "client_config": {"command": [alias], "filetypes": [entry["language"]],
                              "root_markers": [".git"]},
            "note": "the agent drives the server through JSON-RPC; no network needed"}


def code_search(query: str, docs: Any, k: int = 5) -> Dict[str, Any]:
    """BM25 ranking over code/doc snippets (no embeddings, fully offline)."""
    text = rb.clean(query, 400)
    items = [d for d in _as_list(docs) if d]
    if not text or not items:
        return {"ok": False, "error": "query and docs required"}
    scored = []
    for index, item in enumerate(items):
        body = _text_of(item)
        label = rb.clean(item.get("path") or item.get("name") or item.get("id") or "doc-%d" % index, 120) \
            if isinstance(item, dict) else "doc-%d" % index
        scored.append({"doc": label, "score": round(rb.bm25_score(text, body), 4),
                       "excerpt": rb.clean(body, 200)})
    scored.sort(key=lambda r: (-r["score"], r["doc"]))
    top = [row for row in scored[: max(1, min(int(k or 5), 50))] if row["score"] > 0]
    return {"ok": True, "query": text, "docs": len(items), "matches": len(top),
            "results": top, "verdict": "found" if top else "no lexical match"}


# =========================================================================== #
# code-quality domain
# =========================================================================== #
_SEVERITY_WEIGHT = {"critical": 4, "high": 3, "error": 3, "medium": 2, "warning": 2,
                    "low": 1, "info": 1, "style": 1}


def lint_plan(issues: Any) -> Dict[str, Any]:
    """Cluster lint findings into a fix order with an effort estimate."""
    rows = []
    for issue in _as_list(issues):
        if isinstance(issue, dict):
            rows.append({"rule": rb.clean(issue.get("rule") or issue.get("code") or issue.get("message"), 80),
                         "file": rb.clean(issue.get("file") or issue.get("path"), 200),
                         "line": issue.get("line"),
                         "severity": rb.clean(issue.get("severity") or "warning", 20).lower(),
                         "fixable": bool(issue.get("fixable"))})
        elif issue:
            rows.append({"rule": rb.clean(issue, 80), "file": "", "line": None,
                         "severity": "warning", "fixable": False})
    if not rows:
        return {"ok": False, "error": "issues list required",
                "example": [{"rule": "E501", "file": "a.py", "severity": "low", "fixable": True}]}
    clusters: Dict[str, Dict[str, Any]] = {}
    per_file: Dict[str, int] = {}
    for row in rows:
        key = row["rule"] or "unknown"
        cluster = clusters.setdefault(key, {"rule": key, "count": 0, "fixable": 0,
                                            "severity": row["severity"], "files": set()})
        cluster["count"] += 1
        cluster["fixable"] += 1 if row["fixable"] else 0
        cluster["files"].add(row["file"])
        if _SEVERITY_WEIGHT.get(row["severity"], 1) > _SEVERITY_WEIGHT.get(cluster["severity"], 1):
            cluster["severity"] = row["severity"]
        per_file[row["file"]] = per_file.get(row["file"], 0) + 1
    ordered = []
    for cluster in clusters.values():
        cluster["files"] = len(cluster["files"])
        cluster["minutes"] = round(cluster["fixable"] * 0.5 + (cluster["count"] - cluster["fixable"]) * 2.0, 1)
        ordered.append(cluster)
    ordered.sort(key=lambda c: (-c["fixable"], -_SEVERITY_WEIGHT.get(c["severity"], 1),
                                -c["count"], c["rule"]))
    for index, cluster in enumerate(ordered, 1):
        cluster["fix_order"] = index
    total_minutes = round(sum(c["minutes"] for c in ordered), 1)
    return {"ok": True, "findings": len(rows), "rules": len(ordered),
            "auto_fixable": sum(c["fixable"] for c in ordered),
            "clusters": ordered,
            "hot_files": sorted(per_file.items(), key=lambda kv: -kv[1])[:5],
            "estimated_minutes": total_minutes,
            "verdict": "auto-fix first" if any(c["fixable"] for c in ordered) else "manual review"}


def format_plan(code: Any, style: Any = None) -> Dict[str, Any]:
    """Detect formatting deviations and return the normalised text (no reflow)."""
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    cfg = style if isinstance(style, dict) else {}
    line_length = int(cfg.get("line_length") or 100)
    indent = int(cfg.get("indent") or 4)
    want_final_newline = bool(cfg.get("final_newline", True))
    violations: Dict[str, int] = {}
    lines = text.split("\n")
    long_lines = [i for i, line in enumerate(lines, 1) if len(line) > line_length]
    if long_lines:
        violations["line_too_long"] = len(long_lines)
    trailing = [i for i, line in enumerate(lines, 1) if line != line.rstrip()]
    if trailing:
        violations["trailing_whitespace"] = len(trailing)
    tabs = [i for i, line in enumerate(lines, 1) if "\t" in line]
    if tabs:
        violations["tab_indent"] = len(tabs)
    crlf = text.count("\r")
    if crlf:
        violations["crlf"] = crlf
    if want_final_newline and not text.endswith("\n"):
        violations["missing_final_newline"] = 1
    quoted_single = len(re.findall(r"'[^'\n]{2,}'", text))
    quoted_double = len(re.findall(r'"[^"\n]{2,}"', text))
    normalised = text.replace("\r\n", "\n").replace("\t", " " * indent)
    normalised = "\n".join(line.rstrip() for line in normalised.split("\n"))
    if want_final_newline and not normalised.endswith("\n"):
        normalised += "\n"
    changed_lines = sum(1 for a, b in zip(text.split("\n"), normalised.split("\n")) if a != b)
    return {"ok": True, "lines": len(lines), "violations": violations,
            "violation_count": sum(violations.values()),
            "quote_style": {"single": quoted_single, "double": quoted_double},
            "changed_lines": changed_lines,
            "normalised_text": normalised,
            "verdict": "formatted" if not violations else "needs formatting",
            "note": "string quoting is reported, never rewritten implicitly"}


def complexity(code: Any) -> Dict[str, Any]:
    """Cyclomatic complexity per function (AST-free, language tolerant)."""
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    lines = text.splitlines()
    funcs: List[Dict[str, Any]] = []
    current: Optional[Dict[str, Any]] = None
    for lineno, line in enumerate(lines, 1):
        header = re.match(r"^(\s*)(?:async\s+)?(?:def|function|fn|func)\s+([A-Za-z_$][\w$]*)", line)
        if header:
            if current:
                funcs.append(current)
            current = {"name": header.group(2), "line": lineno, "complexity": 1,
                       "length": 0, "_indent": len(header.group(1))}
            continue
        if current is not None:
            stripped = line.strip()
            if stripped and not stripped.startswith(("#", "//")):
                current["length"] += 1
            padded = " " + line + " "
            for word in _BRANCH_WORDS:
                if word in padded:
                    current["complexity"] += padded.count(word)
            if stripped and (len(line) - len(line.lstrip())) <= current["_indent"] and lineno > current["line"]:
                if not stripped.startswith((")", "]", "}")):
                    funcs.append(current)
                    current = None
    if current:
        funcs.append(current)
    for func in funcs:
        func.pop("_indent", None)
        score = func["complexity"]
        func["grade"] = ("A" if score <= 5 else "B" if score <= 10 else
                         "C" if score <= 20 else "D" if score <= 40 else "F")
    total = sum(f["complexity"] for f in funcs) or 1
    worst = max(funcs, key=lambda f: f["complexity"], default=None)
    return {"ok": True, "functions": len(funcs), "detail": funcs,
            "average_complexity": round(total / max(1, len(funcs)), 2),
            "max_complexity": worst["complexity"] if worst else 0,
            "worst_function": worst["name"] if worst else None,
            "total_lines": len([l for l in lines if l.strip()]),
            "verdict": "simple" if (not worst or worst["complexity"] <= 10) else "refactor hottest"}


def dead_code(symbols: Any, refs: Any = (), entrypoints: Any = ()) -> Dict[str, Any]:
    """Unreferenced symbols, with an entrypoint whitelist (never flags handlers)."""
    names: List[str] = []
    for item in _as_list(symbols):
        if isinstance(item, dict):
            name = rb.clean(item.get("name") or item.get("symbol"), 80)
        else:
            name = rb.clean(item, 80)
        if name:
            names.append(name)
    if not names:
        return {"ok": False, "error": "symbols list required"}
    counts: Dict[str, int] = {}
    if isinstance(refs, dict):
        counts = {rb.clean(k, 80): int(v or 0) for k, v in refs.items()}
    else:
        for item in _as_list(refs):
            if isinstance(item, dict):
                counts[rb.clean(item.get("name") or item.get("symbol"), 80)] = \
                    int(item.get("count") or 1)
            else:
                counts[rb.clean(item, 80)] = counts.get(rb.clean(item, 80), 0) + 1
    whitelist = {rb.clean(e, 80) for e in _as_list(entrypoints)}
    default_whitelist = {"main", "__init__", "setup", "run", "handler", "lambda_handler",
                         "app", "cli", "test_", "start"}
    dead: List[str] = []
    for name in names:
        if name in whitelist or any(name.startswith(w) or name == w for w in default_whitelist):
            continue
        if counts.get(name, 0) <= 1:      # definition only, or never mentioned
            dead.append(name)
    return {"ok": True, "symbols": len(names), "dead": dead, "dead_count": len(dead),
            "dead_pct": round(100 * len(dead) / max(1, len(names)), 2),
            "whitelisted": sorted(whitelist),
            "verdict": "clean" if not dead else "candidates for removal (verify first)"}


_SAST_RULES: Tuple[Tuple[str, str, str, str], ...] = (
    ("eval_exec", r"\b(?:eval|exec)\s*\(", "high", "CWE-95"),
    ("shell_true", r"subprocess\.[A-Za-z_]+\([^)]*shell\s*=\s*True", "high", "CWE-78"),
    ("os_system", r"\bos\.(?:system|popen)\s*\(", "high", "CWE-78"),
    ("sql_concat", r"(?:execute|executemany)\s*\(\s*[f]?['\"].*(?:SELECT|INSERT|UPDATE|DELETE).*(?:\+|%|\{)", "high", "CWE-89"),
    ("hardcoded_secret", r"(?i)\b(?:password|passwd|secret|api_key|apikey|token)\b\s*=\s*['\"][^'\"]{6,}['\"]", "high", "CWE-798"),
    ("pickle_load", r"\bpickle\.loads?\s*\(", "medium", "CWE-502"),
    ("yaml_load", r"\byaml\.load\s*\((?![^)]*SafeLoader)", "medium", "CWE-502"),
    ("verify_false", r"verify\s*=\s*False", "medium", "CWE-295"),
    ("weak_hash", r"\b(?:md5|sha1)\s*\(", "low", "CWE-327"),
    ("insecure_random", r"\brandom\.(?:random|randint|choice)\s*\(", "low", "CWE-338"),
    ("tempfile_mktemp", r"\btempfile\.mktemp\s*\(", "low", "CWE-377"),
    ("assert_auth", r"\bassert\s+.*(?:auth|admin|permission|token)", "low", "CWE-617"),
)


def sast_scan(code: Any) -> Dict[str, Any]:
    """Pattern-based security review (Semgrep/Bandit style) with CWE mapping."""
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    findings: List[Dict[str, Any]] = []
    for rule, pattern, severity, cwe in _SAST_RULES:
        for match in re.finditer(pattern, text):
            line = text.count("\n", 0, match.start()) + 1
            findings.append({"rule": rule, "severity": severity, "cwe": cwe, "line": line,
                             "excerpt": rb.clean(match.group(0), 140)})
    findings.sort(key=lambda f: (-_SEVERITY_WEIGHT.get(f["severity"], 1), f["line"]))
    counts: Dict[str, int] = {}
    for finding in findings:
        counts[finding["severity"]] = counts.get(finding["severity"], 0) + 1
    return {"ok": True, "findings": findings, "finding_count": len(findings),
            "by_severity": counts, "cwes": sorted({f["cwe"] for f in findings}),
            "verdict": ("block" if counts.get("high") else
                        "review" if findings else "clean")}


_RULE_CATEGORIES = {
    "style": ("E1", "E2", "E3", "W1", "W2", "W3", "C4", "format", "layout", "indent",
              "quotes", "semi", "max-len", "no-tabs", "prettier"),
    "bug": ("F", "E7", "E9", "B", "bug", "no-unused", "no-undef", "correctness",
            "possible", "unreachable"),
    "security": ("S", "B6", "bandit", "security", "injection", "xss", "gitleaks"),
    "performance": ("PERF", "C41", "R09", "performance", "no-await-in-loop", "complexity"),
    "type": ("T", "mypy", "pyright", "type", "no-explicit-any"),
    "naming": ("N", "C01", "naming", "camelcase", "invalid-name"),
}


def rule_map(rules: Any) -> Dict[str, Any]:
    """Map linter rule ids from many tools onto one canonical category."""
    ids = [rb.clean(r if not isinstance(r, dict) else (r.get("id") or r.get("rule")), 60)
           for r in _as_list(rules)]
    ids = [r for r in ids if r]
    if not ids:
        return {"ok": False, "error": "rule ids required", "example": ["E501", "F401", "S301"]}
    mapped: Dict[str, str] = {}
    unknown: List[str] = []
    for rule in ids:
        category = ""
        upper = rule.upper()
        for name, prefixes in _RULE_CATEGORIES.items():
            if any(upper.startswith(p.upper()) or p.lower() in rule.lower() for p in prefixes):
                category = name
                break
        if category:
            mapped[rule] = category
        else:
            unknown.append(rule)
    counts: Dict[str, int] = {}
    for category in mapped.values():
        counts[category] = counts.get(category, 0) + 1
    return {"ok": True, "mapped": mapped, "unknown": unknown,
            "by_category": dict(sorted(counts.items())),
            "coverage_pct": round(100 * len(mapped) / max(1, len(ids)), 2)}


# =========================================================================== #
# dependency-graph domain
# =========================================================================== #
def _parse_requirements(text: str) -> List[Dict[str, Any]]:
    out = []
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or line.startswith("-"):
            continue
        match = re.match(r"^([A-Za-z0-9_.\-\[\]]+)\s*(.*)$", line)
        if not match:
            continue
        name = match.group(1)
        rest = match.group(2).strip()
        extras = re.findall(r"\[([^\]]+)\]", name)
        base = re.sub(r"\[[^\]]+\]", "", name)
        out.append({"name": base.lower(), "constraint": rest,
                    "extras": [e.strip() for part in extras for e in part.split(",")],
                    "raw": line})
    return out


def _parse_package_json(text: str) -> List[Dict[str, Any]]:
    try:
        data = json.loads(text)
    except Exception:
        return []
    out = []
    for section, kind in (("dependencies", "runtime"), ("devDependencies", "dev"),
                          ("peerDependencies", "peer"), ("optionalDependencies", "optional")):
        for name, constraint in (data.get(section) or {}).items():
            out.append({"name": name.lower(), "constraint": str(constraint),
                        "extras": [], "kind": kind, "raw": "%s@%s" % (name, constraint)})
    return out


def dep_graph(manifest: Any, kind: str = "") -> Dict[str, Any]:
    """Parse requirements.txt / package.json / pyproject-style deps into a graph."""
    text = _text_of(manifest)
    if not text.strip():
        return {"ok": False, "error": "manifest text required"}
    mode = rb.clean(kind, 20).lower()
    if not mode:
        if text.lstrip().startswith("{"):
            mode = "package.json"
        elif "[project]" in text or "[tool." in text:
            mode = "pyproject"
        else:
            mode = "requirements"
    if mode in ("package.json", "npm", "node"):
        deps = _parse_package_json(text)
        mode = "package.json"
    elif mode in ("pyproject", "toml"):
        deps = []
        for section in re.findall(r"(?ms)^\[([^\]]+)\]\s*(.*?)(?=^\[|\Z)", text):
            if "dependenc" in section[0]:
                deps.extend(_parse_requirements(re.sub(r"[\"',]", "\n", section[1])))
        mode = "pyproject"
    else:
        deps = _parse_requirements(text)
        mode = "requirements"
    by_name: Dict[str, List[Dict[str, Any]]] = {}
    for dep in deps:
        by_name.setdefault(dep["name"], []).append(dep)
    conflicts = []
    for name, occurrences in by_name.items():
        constraints = [o["constraint"] for o in occurrences if o["constraint"]]
        if len(set(constraints)) > 1:
            conflicts.append({"package": name, "constraints": constraints})
    pinned = sum(1 for d in deps if d["constraint"].startswith("=="))
    return {"ok": True, "kind": mode, "packages": len(deps), "unique": len(by_name),
            "pinned": pinned,
            "loose": len(deps) - pinned,
            "extras": sorted({e for d in deps for e in d["extras"]}),
            "conflicts": conflicts,
            "nodes": [{"name": n, "versions": sorted({o["constraint"] for o in v if o["constraint"]})}
                      for n, v in sorted(by_name.items())],
            "edges": [],
            "verdict": "pinned" if pinned == len(deps) else "pin the loose ones"}


def cycle_check(edges: Any) -> Dict[str, Any]:
    """Detect import/module cycles (Tarjan SCC) and give a topological order."""
    pairs: List[Tuple[str, str]] = []
    for edge in _as_list(edges):
        if isinstance(edge, dict):
            a = rb.clean(edge.get("from") or edge.get("src") or edge.get("a"), 120)
            b = rb.clean(edge.get("to") or edge.get("dst") or edge.get("b"), 120)
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            a, b = rb.clean(edge[0], 120), rb.clean(edge[1], 120)
        else:
            parts = re.split(r"\s*(?:->|=>|,)\s*", rb.clean(edge, 240))
            a, b = (parts + ["", ""])[0], (parts + ["", ""])[1]
        if a and b:
            pairs.append((a, b))
    if not pairs:
        return {"ok": False, "error": "edges required",
                "example": [["app", "db"], ["db", "util"]]}
    graph: Dict[str, List[str]] = {}
    nodes = set()
    for a, b in pairs:
        graph.setdefault(a, []).append(b)
        nodes.update((a, b))
    index: Dict[str, int] = {}
    low: Dict[str, int] = {}
    stack: List[str] = []
    on_stack: set = set()
    sccs: List[List[str]] = []
    counter = [0]

    def _strongconnect(node: str) -> None:
        index[node] = low[node] = counter[0]
        counter[0] += 1
        stack.append(node)
        on_stack.add(node)
        for nxt in graph.get(node, []):
            if nxt not in index:
                _strongconnect(nxt)
                low[node] = min(low[node], low[nxt])
            elif nxt in on_stack:
                low[node] = min(low[node], index[nxt])
        if low[node] == index[node]:
            component = []
            while True:
                item = stack.pop()
                on_stack.discard(item)
                component.append(item)
                if item == node:
                    break
            if len(component) > 1:
                sccs.append(sorted(component))

    for node in sorted(nodes):
        if node not in index:
            _strongconnect(node)
    indeg = {n: 0 for n in nodes}
    for a, _b in pairs:
        indeg[_b] = indeg.get(_b, 0) + 1
    queue = sorted([n for n, d in indeg.items() if d == 0])
    order: List[str] = []
    while queue:
        node = queue.pop(0)
        order.append(node)
        for nxt in sorted(graph.get(node, [])):
            indeg[nxt] -= 1
            if indeg[nxt] == 0:
                queue.append(nxt)
    acyclic = not sccs
    return {"ok": True, "nodes": len(nodes), "edges": len(pairs),
            "cycles": sccs, "cycle_count": len(sccs), "acyclic": acyclic,
            "topological_order": order if acyclic else [],
            "verdict": "DAG" if acyclic else "break the %d cycle(s)" % len(sccs)}


_IMPORT_ALIASES = {
    "python-dotenv": "dotenv", "pyyaml": "yaml", "beautifulsoup4": "bs4",
    "pillow": "pil", "opencv-python": "cv2", "scikit-learn": "sklearn",
    "python-dateutil": "dateutil", "attrs": "attr", "msgpack-python": "msgpack",
    "psycopg2-binary": "psycopg2", "protobuf": "google", "pyjwt": "jwt",
    "typing-extensions": "typing_extensions", "gitpython": "git",
}


def unused_dep(declared: Any, used: Any) -> Dict[str, Any]:
    """Compare declared packages with the imports actually used in the code."""
    decl = [rb.clean(d if not isinstance(d, dict) else d.get("name"), 80).lower()
            for d in _as_list(declared)]
    decl = [d for d in decl if d]
    imports = [rb.clean(u if not isinstance(u, dict) else (u.get("module") or u.get("name")), 80).lower()
               for u in _as_list(used)]
    imports = [i.split(".")[0] for i in imports if i]
    if not decl:
        return {"ok": False, "error": "declared packages required"}
    used_set = set(imports)
    unused: List[str] = []
    for package in decl:
        module = _IMPORT_ALIASES.get(package, package.replace("-", "_"))
        if module in used_set or package.replace("_", "-") in used_set or module not in used_set:
            if module in used_set:
                continue
            if package.replace("-", "_") in used_set or package in used_set:
                continue
            unused.append(package)
    undeclared = sorted(m for m in used_set
                        if not any(m in (d, d.replace("-", "_"), _IMPORT_ALIASES.get(d, "")) for d in decl))
    return {"ok": True, "declared": len(decl), "imported": len(used_set),
            "unused": sorted(unused), "undeclared": undeclared,
            "unused_count": len(unused),
            "verdict": "clean" if not unused and not undeclared else "align manifest and imports"}


_LANG_BY_EXT = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".tsx": "TypeScript",
    ".jsx": "JavaScript", ".go": "Go", ".rs": "Rust", ".java": "Java", ".c": "C",
    ".h": "C", ".cpp": "C++", ".hpp": "C++", ".cs": "C#", ".rb": "Ruby", ".php": "PHP",
    ".sh": "Shell", ".bash": "Shell", ".ps1": "PowerShell", ".sql": "SQL",
    ".md": "Markdown", ".json": "JSON", ".yaml": "YAML", ".yml": "YAML",
    ".html": "HTML", ".css": "CSS", ".kt": "Kotlin", ".swift": "Swift", ".lua": "Lua",
}
_COMMENT_PREFIX = {"Python": ("#",), "Shell": ("#",), "PowerShell": ("#",),
                   "Ruby": ("#",), "YAML": ("#",), "Go": ("//",),
                   "JavaScript": ("//",), "TypeScript": ("//",), "Rust": ("//",),
                   "Java": ("//",), "C": ("//",), "C++": ("//",), "C#": ("//",),
                   "Kotlin": ("//",), "Swift": ("//",), "Lua": ("--",), "SQL": ("--",)}


def loc_stats(files: Any) -> Dict[str, Any]:
    """cloc/tokei/scc style line counting per language (code / comment / blank)."""
    entries: List[Tuple[str, str]] = []
    if isinstance(files, dict):
        entries = [(rb.clean(k, 200), _text_of(v)) for k, v in files.items()]
    else:
        for item in _as_list(files):
            if isinstance(item, dict):
                entries.append((rb.clean(item.get("path") or item.get("name"), 200),
                                _text_of(item.get("text") or item.get("content") or item)))
            else:
                entries.append(("snippet", rb.clean(item, 200000)))
    if not entries:
        return {"ok": False, "error": "files required (dict path->text or list)"}
    per_lang: Dict[str, Dict[str, int]] = {}
    per_file: List[Dict[str, Any]] = []
    for path, text in entries:
        ext = "." + path.rsplit(".", 1)[-1].lower() if "." in path else ""
        lang = _LANG_BY_EXT.get(ext, "Other")
        prefixes = _COMMENT_PREFIX.get(lang, ())
        code = comment = blank = 0
        in_block = False
        for line in text.splitlines():
            stripped = line.strip()
            if not stripped:
                blank += 1
                continue
            if in_block:
                comment += 1
                if "*/" in stripped or '"""' in stripped:
                    in_block = False
                continue
            if stripped.startswith(('"""', "'''")) and stripped.count('"""') % 2 == 1:
                comment += 1
                in_block = True
                continue
            if prefixes and stripped.startswith(prefixes):
                comment += 1
                continue
            if stripped.startswith(("/*", "<!--")):
                comment += 1
                in_block = "*/" not in stripped and "-->" not in stripped
                continue
            code += 1
        bucket = per_lang.setdefault(lang, {"files": 0, "code": 0, "comment": 0, "blank": 0})
        bucket["files"] += 1
        bucket["code"] += code
        bucket["comment"] += comment
        bucket["blank"] += blank
        per_file.append({"path": path, "language": lang, "code": code,
                         "comment": comment, "blank": blank})
    total_code = sum(b["code"] for b in per_lang.values())
    total_comment = sum(b["comment"] for b in per_lang.values())
    per_file.sort(key=lambda r: -r["code"])
    return {"ok": True, "files": len(entries), "languages": per_lang,
            "total_code": total_code, "total_comment": total_comment,
            "comment_ratio": round(total_comment / max(1, total_code + total_comment), 4),
            "top_files": per_file[:10],
            "dominant_language": max(per_lang.items(), key=lambda kv: kv[1]["code"])[0] if per_lang else None}


def dup_code(blocks: Any, threshold: float = 0.8) -> Dict[str, Any]:
    """Duplicate/near-duplicate block detection via token shingles."""
    texts = [_text_of(b) for b in _as_list(blocks) if _text_of(b).strip()]
    if len(texts) < 2:
        return {"ok": False, "error": "at least two non-empty blocks required"}
    cut = rb.clamp(threshold, 0.1, 1.0, 0.8)

    def _shingles(text: str) -> frozenset:
        words = [w for w in re.findall(r"[A-Za-z_]\w*|\S", text) if w not in ("#",)]
        return frozenset(" ".join(words[i:i + 4]) for i in range(max(1, len(words) - 3)))

    sigs = [_shingles(t) for t in texts]
    exact: Dict[str, List[int]] = {}
    for index, text in enumerate(texts):
        exact.setdefault(hashlib.sha256(text.encode()).hexdigest(), []).append(index)
    clusters: List[List[int]] = [sorted(v) for v in exact.values() if len(v) > 1]
    pairs = []
    for i in range(len(texts)):
        for j in range(i + 1, len(texts)):
            same = rb.jaccard(sigs[i], sigs[j])
            if same >= cut:
                pairs.append({"a": i, "b": j, "similarity": round(same, 4)})
    counted = len(exact)
    duplicated = sum(len(v) - 1 for v in exact.values() if len(v) > 1)
    return {"ok": True, "blocks": len(texts), "unique_blocks": counted,
            "exact_duplicate_clusters": clusters,
            "duplicate_blocks": duplicated,
            "duplicate_pct": round(100 * duplicated / len(texts), 2),
            "near_duplicate_pairs": pairs[:50], "threshold": cut,
            "verdict": "DRY" if not duplicated and not pairs else "extract shared helper"}


# =========================================================================== #
# vcs-release domain
# =========================================================================== #
_CONV_TYPES = ("feat", "fix", "docs", "refactor", "test", "chore", "perf", "build", "ci")


def commit_plan(changes: Any) -> Dict[str, Any]:
    """Group a change list into reviewable conventional commits."""
    entries = []
    for item in _as_list(changes):
        if isinstance(item, dict):
            path = rb.clean(item.get("path") or item.get("file"), 200)
            summary = rb.clean(item.get("summary") or item.get("note"), 200)
            kind = rb.clean(item.get("kind") or item.get("type"), 20).lower()
        else:
            path = rb.clean(item, 200)
            summary, kind = "", ""
        if not path and not summary:
            continue
        if not kind:
            low = (path + " " + summary).lower()
            if any(w in low for w in ("test", "spec")):
                kind = "test"
            elif any(w in low for w in ("readme", "doc", "comment")):
                kind = "docs"
            elif any(w in low for w in ("ci", ".yml", ".yaml", "workflow")):
                kind = "ci"
            elif any(w in low for w in ("fix", "bug", "hotfix")):
                kind = "fix"
            elif any(w in low for w in ("refactor", "rename", "move")):
                kind = "refactor"
            else:
                kind = "feat"
        entries.append({"path": path, "summary": summary, "type": kind})
    if not entries:
        return {"ok": False, "error": "changes list required",
                "example": [{"path": "brain/x.py", "summary": "add retry helper"}]}
    groups: Dict[str, List[str]] = {}
    for entry in entries:
        groups.setdefault(entry["type"], []).append(entry["path"] or entry["summary"])
    commits = []
    for kind in sorted(groups, key=lambda k: (_CONV_TYPES.index(k) if k in _CONV_TYPES else 99, k)):
        paths = groups[kind]
        scope = sorted({p.split("/")[0] for p in paths if "/" in p})[:1]
        subject = rb.truncate_words(
            ", ".join(sorted({p.rsplit("/", 1)[-1] for p in paths})[:4]) or kind, 12)
        message = "%s%s: %s" % (kind, "(%s)" % scope[0] if scope else "", subject)
        commits.append({"type": kind, "scope": scope[0] if scope else None,
                        "message": message, "paths": sorted(paths), "files": len(paths)})
    return {"ok": True, "changes": len(entries), "commits": len(commits),
            "plan": commits,
            "verdict": "atomic" if len(commits) <= 5 else "split further"}


def changelog(commits: Any, version: str = "") -> Dict[str, Any]:
    """git-cliff style changelog grouped by conventional type."""
    rows = []
    for item in _as_list(commits):
        if isinstance(item, dict):
            text = rb.clean(item.get("message") or item.get("summary") or item.get("subject"), 240)
            kind = rb.clean(item.get("type"), 20).lower()
            scope = rb.clean(item.get("scope"), 40)
            breaking = bool(item.get("breaking"))
            sha = rb.clean(item.get("sha") or item.get("hash"), 40)
        else:
            text = rb.clean(item, 240)
            kind = scope = ""
            breaking = "BREAKING CHANGE" in text.upper()
            sha = ""
        if not text:
            continue
        if not kind:
            match = re.match(r"^(\w+)(?:\(([^)]+)\))?!?:\s*(.+)$", text)
            if match:
                kind = match.group(1).lower()
                scope = scope or (match.group(2) or "")
                text = match.group(3)
        rows.append({"type": kind or "other", "scope": scope, "text": text,
                     "breaking": breaking, "sha": sha[:7]})
    if not rows:
        return {"ok": False, "error": "commits required"}
    order = ["feat", "fix", "perf", "refactor", "docs", "test", "build", "ci", "chore", "other"]
    sections: Dict[str, List[Dict[str, Any]]] = {}
    for row in rows:
        sections.setdefault(row["type"], []).append(row)
    lines = ["## %s" % (rb.clean(version, 40) or "Unreleased"), ""]
    breaking = [r for r in rows if r["breaking"]]
    if breaking:
        lines.append("### BREAKING CHANGES")
        for row in breaking:
            lines.append("- %s%s" % ("**%s**: " % row["scope"] if row["scope"] else "", row["text"]))
        lines.append("")
    for kind in order:
        if kind not in sections:
            continue
        lines.append("### %s" % kind.capitalize())
        for row in sections[kind]:
            suffix = " (%s)" % row["sha"] if row["sha"] else ""
            lines.append("- %s%s%s" % ("**%s**: " % row["scope"] if row["scope"] else "",
                                       row["text"], suffix))
        lines.append("")
    return {"ok": True, "commits": len(rows), "sections": {k: len(v) for k, v in sections.items()},
            "markdown": "\n".join(lines).strip(),
            "breaking": len(breaking), "version": rb.clean(version, 40) or "Unreleased"}


def semver_bump(commits: Any, current: str = "0.0.0") -> Dict[str, Any]:
    """Decide the next semver from conventional commits, with the reasoning."""
    rows = [c if isinstance(c, dict) else {"message": rb.clean(c, 240)} for c in _as_list(commits)]
    if not rows:
        return {"ok": False, "error": "commits required"}
    base = _norm_version(current) or (0, 0, 0)
    base = (base + (0, 0, 0))[:3]
    has_breaking = False
    kinds: Dict[str, int] = {}
    for row in rows:
        text = rb.clean(row.get("message") or row.get("subject") or row.get("summary"), 240)
        kind = rb.clean(row.get("type"), 20).lower()
        if not kind:
            match = re.match(r"^(\w+)(?:\([^)]*\))?(!)?:", text)
            kind = match.group(1).lower() if match else "other"
            if match and match.group(2):
                has_breaking = True
        if row.get("breaking") or "BREAKING CHANGE" in text.upper() or text.rstrip().endswith("!"):
            has_breaking = True
        kinds[kind] = kinds.get(kind, 0) + 1
    major, minor, patch = base
    if has_breaking and major > 0:
        nxt, reason = (major + 1, 0, 0), "breaking change -> major"
    elif has_breaking:
        nxt, reason = (major, minor + 1, 0), "breaking change on 0.x -> minor"
    elif kinds.get("feat"):
        nxt, reason = (major, minor + 1, 0), "%d feat commit(s) -> minor" % kinds["feat"]
    elif any(kinds.get(k) for k in ("fix", "perf", "refactor")):
        nxt, reason = (major, minor, patch + 1), "fix/perf/refactor -> patch"
    else:
        nxt, reason = (major, minor, patch + 1), "no feature -> patch"
    return {"ok": True, "current": _fmt(base), "next": _fmt(nxt), "reason": reason,
            "breaking": has_breaking, "types": dict(sorted(kinds.items())),
            "tag": "v" + _fmt(nxt),
            "verdict": "major" if nxt[0] != major else ("minor" if nxt[1] != minor else "patch")}


_RISK_DIRS = {
    "security": 3, "auth": 3, "payment": 3, "billing": 3, "migration": 3, "secrets": 3,
    "brain": 2, "api": 2, "core": 2, "db": 2, "tools": 1, "tests": 1, "docs": 1,
}


def pr_review(files: Any, rules: Any = ()) -> Dict[str, Any]:
    """Risk-scored pull-request review plan with a generated checklist."""
    rows = []
    for item in _as_list(files):
        if isinstance(item, dict):
            path = rb.clean(item.get("path") or item.get("file"), 240)
            added = int(item.get("added") or item.get("additions") or 0)
            removed = int(item.get("removed") or item.get("deletions") or 0)
        else:
            path = rb.clean(item, 240)
            added = removed = 0
        if not path:
            continue
        low = path.lower()
        risk = 1
        for key, weight in _RISK_DIRS.items():
            if key in low:
                risk = max(risk, weight)
        rows.append({"path": path, "added": added, "removed": removed,
                     "churn": added + removed, "risk": risk})
    if not rows:
        return {"ok": False, "error": "files list required",
                "example": [{"path": "brain/api/auth.py", "added": 40, "removed": 5}]}
    churn = sum(r["churn"] for r in rows)
    score = min(10.0, round(sum(r["risk"] * (1 + r["churn"] / 200.0) for r in rows) / max(1, len(rows)) * 2, 2))
    hotspots = sorted(rows, key=lambda r: (-r["risk"], -r["churn"]))[:5]
    checklist = ["run the test suite for every touched package",
                 "check for secrets in the diff"]
    if any("test" in r["path"].lower() for r in rows):
        checklist.append("confirm new tests actually fail without the fix")
    else:
        checklist.append("add or update tests for the changed behaviour")
    if any("migration" in r["path"].lower() for r in rows):
        checklist.append("verify the migration is reversible and has a rollback")
    if any(r["risk"] >= 3 for r in rows):
        checklist.append("security review of the high-risk paths before merge")
    if any("doc" in r["path"].lower() for r in rows):
        checklist.append("docs updated next to the code")
    extra = [rb.clean(r, 120) for r in _as_list(rules) if rb.clean(r, 120)]
    return {"ok": True, "files": len(rows), "churn": churn,
            "risk_score": score, "hotspots": hotspots,
            "checklist": checklist + extra,
            "verdict": "needs senior review" if score >= 5 else "normal review"}


def release_plan(version: str, steps: Any = ()) -> Dict[str, Any]:
    """Ordered release runbook with gates and rollback."""
    ver = rb.clean(version, 40) or "0.1.0"
    given = [s if isinstance(s, dict) else {"name": rb.clean(s, 80)} for s in _as_list(steps)]
    default = [
        {"name": "freeze main", "gate": "CI green"},
        {"name": "bump version", "gate": "lockfile updated"},
        {"name": "build artifacts", "gate": "checksums match"},
        {"name": "run full test suite", "gate": "0 failures"},
        {"name": "tag and publish", "gate": "signed tag"},
        {"name": "announce + changelog", "gate": "changelog published"},
    ]
    runbook = given or default
    plan = []
    for index, step in enumerate(runbook, 1):
        plan.append({"step": index, "name": rb.clean(step.get("name"), 120),
                     "gate": rb.clean(step.get("gate") or "manual check", 120),
                     "owner": rb.clean(step.get("owner"), 60) or "agent",
                     "reversible": bool(step.get("reversible", index <= 5))})
    return {"ok": True, "version": ver, "steps": len(plan), "runbook": plan,
            "rollback": ["revert the tag", "redeploy the previous artifact",
                         "restore the database backup if a migration ran"],
            "gates": len(plan),
            "verdict": "ready to release" if len(plan) >= 4 else "too few gates"}


# =========================================================================== #
# shell / history / PATH (Starship, Atuin, direnv, mise, asdf…)
# =========================================================================== #
_ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")


def _visible_len(text: str) -> int:
    return len(_ANSI_RE.sub("", text))


def shell_render(prompt_format: str, context: Any = None, width: int = 120) -> Dict[str, Any]:
    """Render a prompt/status template from context, ANSI-aware, width-bounded.

    `prompt_format` supports `{var}` and `$var` placeholders; missing values render
    empty and are reported.  This is what a prompt engine (Starship) actually does.
    """
    template = rb.clean(prompt_format, 2000)
    if not template:
        return {"ok": False, "error": "prompt_format required",
                "example": "{user}@{host} {dir} {git_branch}"}
    ctx = {rb.clean(k, 60): v for k, v in (context or {}).items()} if isinstance(context, dict) else {}
    missing: List[str] = []

    def _substitute(match: re.Match) -> str:
        key = match.group(1) or match.group(2)
        if key in ctx:
            return str(ctx[key])
        missing.append(key)
        return ""

    rendered = re.sub(r"\{(\w+)\}|\$(\w+)", _substitute, template)
    rendered = re.sub(r"[ \t]{2,}", " ", rendered).strip()
    limit = max(20, min(int(width or 120), 400))
    truncated = False
    if _visible_len(rendered) > limit:
        truncated = True
        plain = _ANSI_RE.sub("", rendered)
        rendered = plain[: limit - 1] + "…"
    segments = [seg for seg in re.split(r"[\s|]+", _ANSI_RE.sub("", rendered)) if seg]
    return {"ok": True, "rendered": rendered, "visible_width": _visible_len(rendered),
            "limit": limit, "truncated": truncated, "segments": segments,
            "missing_values": sorted(set(missing)),
            "fill_rate": round(1.0 - len(set(missing)) / max(1, len(set(missing)) + len(segments)), 4)}


def history_search(query: str, entries: Any, k: int = 5,
                   half_life_days: float = 30.0, now: float = 0.0) -> Dict[str, Any]:
    """Rank shell history: lexical relevance x recency decay x usage frequency."""
    text = rb.clean(query, 200)
    rows = []
    for index, entry in enumerate(_as_list(entries)):
        if isinstance(entry, dict):
            cmd = rb.clean(entry.get("cmd") or entry.get("command") or entry.get("text"), 400)
            age_days = float(entry.get("age_days") or 0.0)
        else:
            cmd = rb.clean(entry, 400)
            age_days = 0.0
        if cmd:
            rows.append({"index": index, "cmd": cmd, "age_days": age_days})
    if not text or not rows:
        return {"ok": False, "error": "query and entries required",
                "example": {"query": "docker", "entries": [{"cmd": "docker ps -a", "age_days": 2}]}}
    half_life = max(1.0, float(half_life_days or 30.0))
    scored = []
    counts: Dict[str, int] = {}
    for row in rows:
        counts[row["cmd"]] = counts.get(row["cmd"], 0) + 1
    for row in rows:
        relevance = rb.bm25_score(text, row["cmd"])
        decay = 0.5 ** (max(0.0, row["age_days"]) / half_life)
        frequency = 1.0 + min(1.0, (counts[row["cmd"]] - 1) * 0.15)
        prefix_bonus = 0.35 if row["cmd"].lower().startswith(text.lower()) else 0.0
        score = round((relevance * decay * frequency) + prefix_bonus, 4)
        scored.append({"cmd": row["cmd"], "score": score,
                       "relevance": round(relevance, 4), "recency": round(decay, 4),
                       "age_days": row["age_days"], "uses": counts[row["cmd"]]})
    scored.sort(key=lambda r: (-r["score"], r["cmd"]))
    top = [row for row in scored[: max(1, min(int(k or 5), 50))] if row["score"] > 0]
    return {"ok": True, "query": text, "entries": len(rows), "matches": len(top),
            "results": top, "half_life_days": half_life,
            "verdict": "found" if top else "no history match"}


def path_resolve(tools: Any, dirs: Any = (), home: str = "") -> Dict[str, Any]:
    """Resolve PATH precedence for version managers and shim directories."""
    entries = []
    for item in _as_list(tools):
        if not isinstance(item, dict):
            continue
        name = rb.clean(item.get("name"), 80)
        shim = rb.clean(item.get("shim") or item.get("dir"), 200)
        managed = [rb.clean(m, 40).lower() for m in _as_list(item.get("manages"))]
        if name and shim:
            entries.append({"name": name, "shim": shim, "manages": managed})
    extra_dirs = [rb.clean(d, 200) for d in _as_list(dirs) if rb.clean(d, 200)]
    if not entries and not extra_dirs:
        return {"ok": False, "error": "tools (name+shim) or dirs required",
                "example": {"tools": [{"name": "mise", "shim": "~/.local/share/mise/shims",
                                       "manages": ["node", "python"]}]}}
    ordered = []
    seen = set()
    for entry in entries:
        if entry["shim"] in seen:
            continue
        seen.add(entry["shim"])
        ordered.append(entry["shim"])
    for directory in extra_dirs:
        if directory not in seen:
            seen.add(directory)
            ordered.append(directory)
    owners: Dict[str, List[str]] = {}
    for entry in entries:
        for runtime in entry["manages"]:
            owners.setdefault(runtime, []).append(entry["name"])
    warnings = []
    for runtime, names in sorted(owners.items()):
        if len(names) > 1:
            warnings.append("%s managed by %s — only the first shim wins"
                            % (runtime, " and ".join(names)))
    path_value = ":".join(ordered)
    if home:
        path_value = path_value.replace("~", rb.clean(home, 200))
    return {"ok": True, "path": path_value, "precedence": ordered,
            "tools": len(entries), "runtimes": sorted(owners),
            "warnings": warnings,
            "verdict": "single owner" if not warnings else "resolve the overlaps first"}


# =========================================================================== #
# CI workflow plan (act / actionlint)
# =========================================================================== #
def workflow_plan(workflow: Any) -> Dict[str, Any]:
    """Parse a GitHub-Actions style workflow (indentation based) into a job DAG."""
    text = _text_of(workflow)
    if not text.strip():
        return {"ok": False, "error": "workflow text required"}
    jobs: Dict[str, Dict[str, Any]] = {}
    current: Optional[str] = None
    in_jobs = False
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip())
        stripped = raw.strip()
        if indent == 0:
            in_jobs = stripped.startswith("jobs:")
            current = None
            continue
        if in_jobs and indent <= 4:
            match = re.match(r"^([A-Za-z0-9_.-]+):\s*$", stripped)
            if match:
                current = match.group(1)
                jobs[current] = {"name": current, "needs": [], "runs_on": "",
                                 "steps": 0, "matrix": False}
                continue
        if current:
            needs = re.match(r"^needs:\s*(.+)$", stripped)
            if needs:
                raw_needs = needs.group(1).strip("[] ")
                jobs[current]["needs"] = [n.strip().strip("'\"") for n in raw_needs.split(",") if n.strip()]
            runs = re.match(r"^runs-on:\s*(.+)$", stripped)
            if runs:
                jobs[current]["runs_on"] = rb.clean(runs.group(1), 80)
            if stripped.startswith("matrix:"):
                jobs[current]["matrix"] = True
            if re.match(r"^-\s+(name|uses|run):", stripped):
                jobs[current]["steps"] += 1
    if not jobs:
        return {"ok": False, "error": "no jobs found", "hint": "expects a jobs: block"}
    unknown = sorted({n for job in jobs.values() for n in job["needs"] if n not in jobs})
    levels: Dict[int, List[str]] = {}

    def _level(name: str, seen: Tuple[str, ...] = ()) -> int:
        if name in seen:
            return 0
        deps = [d for d in jobs[name]["needs"] if d in jobs]
        return 0 if not deps else 1 + max(_level(d, seen + (name,)) for d in deps)

    for name in jobs:
        levels.setdefault(_level(name), []).append(name)
    cyclic = [name for name in jobs if name in _level_cycle_names(jobs)]
    return {"ok": not unknown and not cyclic, "jobs": len(jobs),
            "detail": [jobs[k] for k in sorted(jobs)],
            "unknown_needs": unknown, "cycles": cyclic,
            "parallel_waves": [sorted(levels[k]) for k in sorted(levels)],
            "matrix_jobs": [k for k, v in jobs.items() if v["matrix"]],
            "local_run": "act -j " + ",".join(sorted(jobs)) if jobs else "",
            "verdict": "runnable" if not unknown and not cyclic else "fix the graph"}


def _level_cycle_names(jobs: Dict[str, Dict[str, Any]]) -> set:
    """Nodes that sit on a needs-cycle (DFS colouring)."""
    colour: Dict[str, int] = {}
    bad: set = set()

    def _visit(node: str) -> None:
        colour[node] = 1
        for dep in jobs.get(node, {}).get("needs", []):
            if dep not in jobs:
                continue
            if colour.get(dep) == 1:
                bad.add(node)
                bad.add(dep)
            elif colour.get(dep) is None:
                _visit(dep)
        colour[node] = 2

    for name in jobs:
        if colour.get(name) is None:
            _visit(name)
    return bad


# =========================================================================== #
# type review (mypy / pyright / pyrefly / ty / basedpyright)
# =========================================================================== #
def type_review(code: Any) -> Dict[str, Any]:
    """Type-annotation coverage and escape-hatch audit for a Python module."""
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    functions = re.findall(r"(?m)^(\s*)(?:async\s+)?def\s+(\w+)\s*\(([^)]*)\)\s*(->[^:]+)?:", text)
    annotated = 0
    missing: List[Dict[str, Any]] = []
    for indent, name, params, returns in functions:
        args = [a.strip() for a in params.split(",") if a.strip() and a.strip() not in ("self", "cls", "*", "/")]
        untyped = [a.split(":")[0].strip() for a in args if ":" not in a]
        has_return = bool(returns)
        if not untyped and has_return:
            annotated += 1
        else:
            missing.append({"function": name, "untyped_params": untyped,
                            "missing_return": not has_return})
    any_count = len(re.findall(r"\bAny\b", text))
    ignores = len(re.findall(r"#\s*type:\s*ignore", text))
    casts = len(re.findall(r"\bcast\(", text))
    total = len(functions)
    coverage = round(100 * annotated / max(1, total), 2)
    score = max(0.0, coverage - 2.0 * ignores - 1.0 * any_count)
    return {"ok": True, "functions": total, "fully_annotated": annotated,
            "coverage_pct": coverage, "missing": missing[:40],
            "any_usage": any_count, "type_ignores": ignores, "casts": casts,
            "strictness_score": round(score, 2),
            "verdict": ("strict-ready" if coverage >= 90 and ignores == 0 else
                        "annotate the public API first" if coverage < 60 else "review the escapes")}


# =========================================================================== #
# taint / dataflow reachability (CodeQL, Joern, Infer)
# =========================================================================== #
def taint_plan(edges: Any, sources: Any, sinks: Any, max_paths: int = 10) -> Dict[str, Any]:
    """Bounded source->sink reachability over an edge list (taint analysis core)."""
    graph: Dict[str, List[str]] = {}
    for edge in _as_list(edges):
        if isinstance(edge, dict):
            a, b = rb.clean(edge.get("from") or edge.get("src"), 120), rb.clean(edge.get("to") or edge.get("dst"), 120)
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            a, b = rb.clean(edge[0], 120), rb.clean(edge[1], 120)
        else:
            parts = re.split(r"\s*(?:->|=>)\s*", rb.clean(edge, 240))
            a, b = (parts + ["", ""])[0], (parts + ["", ""])[1]
        if a and b:
            graph.setdefault(a, []).append(b)
    src = [rb.clean(s, 120) for s in _as_list(sources) if rb.clean(s, 120)]
    snk = {rb.clean(s, 120) for s in _as_list(sinks) if rb.clean(s, 120)}
    if not graph or not src or not snk:
        return {"ok": False, "error": "edges, sources and sinks required",
                "example": {"edges": [["request", "parse"], ["parse", "query"]],
                            "sources": ["request"], "sinks": ["query"]}}
    paths: List[List[str]] = []

    def _walk(node: str, trail: List[str]) -> None:
        if len(paths) >= max(1, min(int(max_paths or 10), 100)):
            return
        if node in snk and len(trail) > 1:
            paths.append(trail)
            return
        for nxt in graph.get(node, []):
            if nxt in trail:
                continue
            _walk(nxt, trail + [nxt])

    for source in src:
        _walk(source, [source])
    reachable = sorted({node for path in paths for node in path})
    return {"ok": True, "sources": len(src), "sinks": len(snk),
            "paths": paths, "path_count": len(paths), "reachable_nodes": reachable,
            "vulnerable": bool(paths),
            "verdict": "sanitise the %d path(s)" % len(paths) if paths else "no flow found"}


# =========================================================================== #
# import ordering + prose/typo review (isort, Vale, codespell, typos)
# =========================================================================== #
def import_order(code: Any, first_party: Any = ()) -> Dict[str, Any]:
    """Classify and sort Python imports into stdlib / third-party / local groups."""
    import sys as _sys
    text = _text_of(code)
    if not text.strip():
        return {"ok": False, "error": "code text required"}
    stdlib = set(getattr(_sys, "stdlib_module_names", ()) or ())
    local_prefixes = {rb.clean(p, 60) for p in _as_list(first_party) if rb.clean(p, 60)}
    groups: Dict[str, List[str]] = {"stdlib": [], "third_party": [], "local": []}
    seen_counts: Dict[str, int] = {}
    lines = text.splitlines()
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("from .") or stripped.startswith("import ."):
            module = stripped.split()[1]
            key = "local"
        else:
            match = re.match(r"^(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", stripped)
            if not match:
                continue
            module = (match.group(1) or match.group(2))
            root = module.split(".")[0]
            if root in stdlib:
                key = "stdlib"
            elif root in local_prefixes:
                key = "local"
            else:
                key = "third_party"
        groups[key].append(stripped)
        seen_counts[stripped] = seen_counts.get(stripped, 0) + 1
    duplicates = sorted(k for k, v in seen_counts.items() if v > 1)
    ordered_lines: List[str] = []
    for key in ("stdlib", "third_party", "local"):
        block = sorted(set(groups[key]), key=lambda s: s.lower())
        if block:
            ordered_lines.extend(block)
            ordered_lines.append("")
    original = [l.strip() for l in lines if re.match(r"^(?:from\s+[\w.]+\s+import|import\s+[\w.]+)", l.strip())]
    sorted_block = [l for l in ordered_lines if l]
    moved = sum(1 for a, b in zip(original, sorted_block) if a != b)
    return {"ok": True, "imports": sum(len(v) for v in groups.values()),
            "groups": {k: len(v) for k, v in groups.items()},
            "sorted_block": sorted_block, "already_sorted": original == sorted_block,
            "lines_moved": moved, "duplicates": duplicates,
            "verdict": "sorted" if original == sorted_block and not duplicates else "reorder needed"}


_PASSIVE_RE = re.compile(r"\b(?:was|were|is|are|been|being)\s+\w+(?:ed|en)\b", re.I)
_WEASEL = ("very", "really", "quite", "some", "various", "several", "many", "few",
           "clearly", "obviously", "simply", "just", "actually", "basically")


def prose_lint(text: Any, max_sentence_words: int = 25) -> Dict[str, Any]:
    """Vale-style prose review: sentence length, passive voice, weasel words."""
    body = rb.clean(text, 20000)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", body) if s.strip()]
    words = re.findall(r"[A-Za-z']+", body)
    lengths = [len(re.findall(r"[A-Za-z']+", s)) for s in sentences]
    long_sentences = [{"sentence": rb.clean(s, 120), "words": n}
                      for s, n in zip(sentences, lengths) if n > max_sentence_words]
    passive = _PASSIVE_RE.findall(body)
    weasels = {w: len(re.findall(r"\b%s\b" % w, body, re.I)) for w in _WEASEL}
    weasels = {k: v for k, v in weasels.items() if v}
    syllables = sum(max(1, len(re.findall(r"[aeiouy]+", w.lower()))) for w in words) if words else 0
    asl = len(words) / max(1, len(sentences))
    asw = syllables / max(1, len(words))
    flesch = round(206.835 - 1.015 * asl - 84.6 * asw, 1)
    repeated = sorted({w for w in words if len(re.findall(r"\b%s\b" % re.escape(w), body, re.I)) > max(3, len(words) // 40)},
                      key=str.lower)
    issues = len(long_sentences) + len(passive) + sum(weasels.values())
    return {"ok": True, "sentences": len(sentences), "words": len(words),
            "avg_sentence_words": round(asl, 1), "long_sentences": long_sentences[:10],
            "passive_voice": len(passive), "weasel_words": weasels,
            "reading_ease": flesch,
            "reading_level": ("easy" if flesch >= 60 else "moderate" if flesch >= 40 else "hard"),
            "repeated_terms": repeated[:10], "issues": issues,
            "verdict": "clear" if issues == 0 else "tighten %d issue(s)" % issues}


_TYPOS = {
    "teh": "the", "recieve": "receive", "recieved": "received", "seperate": "separate",
    "seperated": "separated", "occured": "occurred", "occurance": "occurrence",
    "definately": "definitely", "adress": "address", "sucess": "success",
    "successfull": "successful", "neccessary": "necessary", "necesary": "necessary",
    "acheive": "achieve", "arguement": "argument", "comming": "coming",
    "comitted": "committed", "dependant": "dependent", "existance": "existence",
    "foriegn": "foreign", "goverment": "government", "independant": "independent",
    "maintainance": "maintenance", "occassion": "occasion", "persistant": "persistent",
    "priviledge": "privilege", "refered": "referred", "relevent": "relevant",
    "resistence": "resistance", "responsability": "responsibility",
    "supercede": "supersede", "treshold": "threshold", "untill": "until",
    "wierd": "weird", "writting": "writing", "accomodate": "accommodate",
    "alot": "a lot", "cant": "can't", "dont": "don't", "doesnt": "doesn't",
    "isnt": "isn't", "wasnt": "wasn't", "wont": "won't", "wouldnt": "wouldn't",
    "shouldnt": "shouldn't", "couldnt": "couldn't", "unneccessary": "unnecessary",
}


def spell_scan(text: Any, extra_words: Any = ()) -> Dict[str, Any]:
    """Common-typo + doubled-word detection over prose, code comments and docs."""
    body = rb.clean(text, 200000)
    if not body.strip():
        return {"ok": False, "error": "text required"}
    ignore = {rb.clean(w, 60).lower() for w in _as_list(extra_words) if rb.clean(w, 60)}
    findings: List[Dict[str, Any]] = []
    for lineno, line in enumerate(body.splitlines(), 1):
        for word in re.findall(r"[A-Za-z']+", line):
            low = word.lower()
            if low in ignore:
                continue
            if low in _TYPOS:
                findings.append({"line": lineno, "word": word, "suggestion": _TYPOS[low],
                                 "kind": "typo"})
        for match in re.finditer(r"\b(\w+)\s+\1\b", line, re.I):
            if match.group(1).lower() not in ("that", "had"):
                findings.append({"line": lineno, "word": match.group(0),
                                 "suggestion": match.group(1), "kind": "doubled word"})
    return {"ok": True, "findings": findings[:200], "count": len(findings),
            "verdict": "clean" if not findings else "%d fix(es)" % len(findings)}


# =========================================================================== #
# history rewrite + dependency update policy (git-filter-repo, Renovate)
# =========================================================================== #
def history_plan(paths: Any, keep: Any = (), drop: Any = (), max_mb: float = 100.0) -> Dict[str, Any]:
    """Plan a git history rewrite (git-filter-repo style) with size evidence."""
    entries = []
    for item in _as_list(paths):
        if not isinstance(item, dict):
            continue
        name = rb.clean(item.get("path") or item.get("name"), 300)
        if not name:
            continue
        try:
            size = float(item.get("size_bytes") or 0)
        except Exception:
            size = 0.0
        entries.append({"path": name, "size_bytes": size,
                        "commits": int(item.get("commits") or 0),
                        "referenced": bool(item.get("referenced"))})
    if not entries:
        return {"ok": False, "error": "paths required",
                "example": [{"path": "data/big.bin", "size_bytes": 10485760, "commits": 3}]}
    keep_patterns = [rb.clean(k, 200) for k in _as_list(keep) if rb.clean(k, 200)]
    drop_patterns = [rb.clean(d, 200) for d in _as_list(drop) if rb.clean(d, 200)]
    removed, retained = [], []
    for entry in entries:
        target = drop_patterns and any(p in entry["path"] for p in drop_patterns)
        if keep_patterns and not any(p in entry["path"] for p in keep_patterns):
            target = True
        (removed if target else retained).append(entry)
    before = sum(e["size_bytes"] for e in entries)
    after = sum(e["size_bytes"] for e in retained)
    risks = [e["path"] for e in removed if e["commits"] > 50]
    over = before > max_mb * 1024 * 1024
    return {"ok": True, "paths": len(entries), "remove": [e["path"] for e in removed],
            "keep": [e["path"] for e in retained],
            "size_before_mb": round(before / 1048576, 2),
            "size_after_mb": round(after / 1048576, 2),
            "saved_mb": round((before - after) / 1048576, 2),
            "rewrite_required": bool(removed) or over,
            "risks": risks,
            "verdict": ("rewrite worth it" if (before - after) > 10 * 1024 * 1024 else
                        "rewrite not worth the risk")}


def update_plan(deps: Any, policy: Any = None) -> Dict[str, Any]:
    """Renovate/Dependabot style bump policy: what to upgrade, group and defer."""
    cfg = policy if isinstance(policy, dict) else {}
    allow_major = bool(cfg.get("allow_major", False))
    group = bool(cfg.get("group", True))
    pin = bool(cfg.get("pin", True))
    rows = []
    for item in _as_list(deps):
        if not isinstance(item, dict):
            continue
        name = rb.clean(item.get("name") or item.get("package"), 120)
        if not name:
            continue
        current = _norm_version(item.get("current") or item.get("from"))
        latest = _norm_version(item.get("latest") or item.get("to"))
        if not latest:
            continue
        if current is None:
            level = "pin"
        elif current[0] != latest[0]:
            level = "major"
        elif (current + (0, 0))[1] != (latest + (0, 0))[1]:
            level = "minor"
        else:
            level = "patch"
        rows.append({"name": name, "current": _fmt(current) or None,
                     "latest": _fmt(latest), "level": level})
    if not rows:
        return {"ok": False, "error": "deps required",
                "example": [{"name": "fastapi", "current": "0.110.0", "latest": "0.115.2"}]}
    accepted, deferred = [], []
    for row in rows:
        if row["level"] == "major" and not allow_major:
            deferred.append(dict(row, reason="major blocked by policy"))
        elif row["level"] == "pin" and not pin:
            deferred.append(dict(row, reason="unpinned, policy keeps floating"))
        else:
            accepted.append(row)
    groups: Dict[str, List[str]] = {}
    if group:
        for row in accepted:
            groups.setdefault(row["level"], []).append(row["name"])
    return {"ok": True, "deps": len(rows), "upgrade": accepted, "deferred": deferred,
            "upgrade_count": len(accepted), "groups": groups,
            "risk": ("high" if any(r["level"] == "major" for r in accepted) else
                     "low" if all(r["level"] == "patch" for r in accepted) else "medium"),
            "verdict": "%d to update" % len(accepted)}


__all__ = [
    # dev-toolchain
    "toolchain_plan", "version_resolve", "env_matrix", "hook_plan", "build_cache_plan",
    "shell_render", "history_search", "path_resolve", "workflow_plan",
    # code-intel
    "symbol_index", "refs", "ast_query", "rewrite_plan", "lsp_capabilities", "code_search",
    # code-quality
    "lint_plan", "format_plan", "complexity", "dead_code", "sast_scan", "rule_map",
    "type_review", "taint_plan", "import_order", "prose_lint", "spell_scan",
    # dependency-graph
    "dep_graph", "cycle_check", "unused_dep", "loc_stats", "dup_code",
    # vcs-release
    "commit_plan", "changelog", "semver_bump", "pr_review", "release_plan",
    "history_plan", "update_plan",
]