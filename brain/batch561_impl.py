"""Wave-9 implementations for batch #161-#852 (#561-#610).

Behind these repos:

  markdown-render  remark, markdown-it, marked, MDX, Python-Markdown, mistune
  templating       Jinja, Handlebars, Liquid, Nunjucks, Tera
  scaffolding      Cookiecutter, Copier, Yeoman, Hygen
  config-format    PyYAML, js-yaml, jsonschema
  data-cli         gojq, jaq, yq, fx, jless, dasel, Miller, csvkit, xsv,
                   VisiData, q, sqlite-utils, Datasette
  database-cli     pgcli, mycli, litecli, usql, Harlequin
  fast-serde       msgspec, orjson, cattrs, attrs, returns, toolz,
                   more-itertools, boltons

House code, stdlib only, offline.  Nothing renders a document, runs a template,
scaffolds a project, queries a database or evaluates jq: every op is a plan, a
validation or an audit of caller-supplied text.  The safety checks are the point:
templating and YAML are the two most common remote-code-execution vectors in tool
chains, so template_safety_audit and yaml_risk_check are real analyses.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List

from brain import repo_bridge as rb


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    if isinstance(value, str):
        text = value.strip()
        if text.startswith("["):
            try:
                import json
                parsed = json.loads(text)
                if isinstance(parsed, list):
                    return parsed
            except Exception:
                pass
        return [text] if text else []
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


def _int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except Exception:
        return default


def _missing(what: str, example: Any) -> Dict[str, Any]:
    return {"ok": False, "error": what + " required", "example": example}


def _round(value: float, digits: int = 2) -> float:
    return round(float(value), digits)


def _text(value: Any, limit: int = 200000) -> str:
    if isinstance(value, str):
        return value[:limit]
    return str(value or "")[:limit]


# =========================================================================== #
# markdown-render
# =========================================================================== #
_MD_FLAVORS = {"commonmark", "gfm", "mdx", "kramdown", "pandoc"}


def md_render_plan(source: str = "", flavor: str = "gfm",
                   target: str = "html") -> Dict[str, Any]:
    """Plan a markdown render: flavour support, features used, and the safe path."""
    text = _text(source)
    if not text.strip():
        return _missing("source", {"source": "# Title\n\nSome **bold** text.",
                                   "flavor": "gfm", "target": "html"})
    fl = rb.clean(flavor or "gfm", 20).lower()
    tgt = rb.clean(target or "html", 20).lower()
    if fl not in _MD_FLAVORS:
        fl = "gfm"
    features, unsupported = [], []
    checks = {
        "tables": r"^\s*\|.*\|",
        "task-lists": r"^\s*[-*]\s+\[[ xX]\]",
        "footnotes": r"\[\^[^\]]+\]",
        "strikethrough": r"~~[^~]+~~",
        "math": r"\$\$?[^$]+\$\$?",
        "mdx-jsx": r"<[A-Z][A-Za-z0-9]*[\s/>]",
        "raw-html": r"<[a-zA-Z][^>]*>",
    }
    for name, pattern in checks.items():
        if re.search(pattern, text, re.M):
            features.append(name)
            if name == "mdx-jsx" and fl != "mdx":
                unsupported.append("mdx-jsx (needs the mdx flavour)")
            if name == "math" and fl in ("commonmark",):
                unsupported.append("math (needs an extension)")
    words = len(text.split())
    return {
        "ok": True, "flavor": fl, "target": tgt, "words": words,
        "lines": text.count("\n") + 1, "features": features,
        "unsupported": unsupported,
        "pipeline": (["parse to an AST", "sanitise the AST", "render to %s" % tgt]
                     if tgt == "html" else
                     ["parse to an AST", "transform the AST", "serialise to %s" % tgt]),
        "advice": ["sanitise AFTER parsing, not with regex on the source",
                   "keep raw HTML off unless the source is trusted"],
        "verdict": "render plan ready" if not unsupported else "needs extensions",
    }


def md_ast_audit(source: str = "") -> Dict[str, Any]:
    """Audit markdown structure: heading levels, links, images and code fences."""
    text = _text(source)
    if not text.strip():
        return _missing("source", {"source": "# Title\n\n## Section\n\n[link](https://x)"})
    headings = re.findall(r"^(#{1,6})\s+(.+)$", text, re.M)
    levels = [len(h[0]) for h in headings]
    problems = []
    for i in range(1, len(levels)):
        if levels[i] > levels[i - 1] + 1:
            problems.append("heading jumps from %d to %d (skips a level)"
                            % (levels[i - 1], levels[i]))
    if not levels:
        problems.append("no headings: the document has no structure")
    if levels and levels[0] != 1:
        problems.append("document does not start with an H1")
    links = re.findall(r"\[([^\]]*)\]\(([^)]+)\)", text)
    images = [l for l in links if l[1].startswith("data:") or
              re.search(r"\.(png|jpe?g|gif|svg|webp)$", l[1], re.I)]
    empty_alt = [l for l in images if not l[0].strip()]
    if empty_alt:
        problems.append("%d image(s) with empty alt text" % len(empty_alt))
    fences = text.count("```")
    if fences % 2:
        problems.append("unclosed code fence")
    return {
        "ok": True, "headings": len(headings), "levels": levels,
        "links": len(links), "images": len(images),
        "code_fences": fences // 2, "problems": problems,
        "verdict": "structure OK" if not problems else "%d problem(s)" % len(problems),
    }


def md_safety_check(source: str = "", allow_html: bool = False) -> Dict[str, Any]:
    """Find the markdown-driven injection vectors (the real ones)."""
    text = _text(source)
    if not text.strip():
        return _missing("source", {"source": "[click](javascript:alert(1))",
                                   "allow_html": False})
    findings = []
    checks = [
        (r"\]\(\s*javascript:", "critical", "javascript-url", "javascript: link executes code"),
        (r"\]\(\s*data:text/html", "high", "data-url", "data: HTML can be a page"),
        (r"<script\b", "critical", "script-tag", "script tag in markdown"),
        (r"<iframe\b", "high", "iframe", "iframe embeds external content"),
        (r"\bon\w+\s*=", "high", "event-handler", "inline event handler"),
        (r"!\[[^\]]*\]\(file://", "medium", "file-url", "file:// URL leaks local paths"),
        (r"\bjavascript\s*:", "high", "raw-scheme", "javascript scheme present"),
        (r"\{\{.*\}\}", "medium", "template-syntax", "template braces will be evaluated if rendered through a template engine"),
    ]
    for pattern, severity, code, detail in checks:
        if re.search(pattern, text, re.I):
            findings.append({"severity": severity, "code": code, "detail": detail})
    if allow_html and any(f["code"] == "script-tag" for f in findings):
        findings.append({"severity": "critical", "code": "html-allowed",
                         "detail": "raw HTML allowed AND a script tag is present"})
    order = {"critical": 3, "high": 2, "medium": 1}
    worst = max((order.get(f["severity"], 0) for f in findings), default=0)
    return {
        "ok": True, "findings": findings, "allow_html": bool(allow_html),
        "verdict": ("unsafe to render" if worst >= 3 else "sanitise first" if worst == 2
                    else "review" if worst == 1 else "no injection vectors found"),
        "rules": ["parse then sanitise; never regex-strip HTML",
                  "allow only http(s) and mailto URL schemes",
                  "escape before insert, not after"],
    }


# =========================================================================== #
# templating
# =========================================================================== #
_TEMPLATE_ENGINES = {
    "jinja": {"autoescape_default": True, "sandbox": "SandboxedEnvironment"},
    "handlebars": {"autoescape_default": True, "sandbox": "escape by default"},
    "liquid": {"autoescape_default": True, "sandbox": "whitelist filters"},
    "nunjucks": {"autoescape_default": True, "sandbox": "autoescape"},
    "tera": {"autoescape_default": True, "sandbox": "autoescape"},
}


def template_plan(fields: Any = None, engine: str = "jinja",
                  autoescape: bool = True) -> Dict[str, Any]:
    """Plan a template render: the variable contract and the escaping rules."""
    names = [rb.clean(f.get("name") if isinstance(f, dict) else f, 60)
             for f in _as_list(fields)]
    names = [n for n in names if n]
    eng = rb.clean(engine or "jinja", 20).lower()
    if not names:
        return _missing("fields", {"fields": ["name", "title"], "engine": "jinja",
                                   "autoescape": True})
    spec = _TEMPLATE_ENGINES.get(eng)
    if spec is None:
        return {"ok": False, "error": "unknown engine %r" % eng,
                "known": sorted(_TEMPLATE_ENGINES)}
    warnings = []
    if not autoescape:
        warnings.append("autoescape off: any user value can inject markup")
    return {
        "ok": True, "engine": eng, "fields": names, "field_count": len(names),
        "autoescape": bool(autoescape),
        "sandbox": spec["sandbox"],
        "context": {name: "<%s>" % name for name in names},
        "warnings": warnings,
        "rules": ["a template never builds a query or a shell command",
                  "undefined variables must raise, not render empty",
                  "keep logic out of the template"],
        "verdict": "template plan ready" if not warnings else "%d warning(s)" % len(warnings),
    }


def template_safety_audit(source: str = "", engine: str = "jinja") -> Dict[str, Any]:
    """Audit a template for SSTI and sandbox-escape patterns (real analysis)."""
    text = _text(source)
    if not text.strip():
        return _missing("source", {"source": "{{ config.__class__.__init__.__globals__ }}",
                                   "engine": "jinja"})
    eng = rb.clean(engine or "jinja", 20).lower()
    findings = []
    checks = [
        (r"__class__|__mro__|__subclasses__|__globals__|__builtins__",
         "critical", "sandbox-escape", "dunder traversal can reach Python internals"),
        (r"\b(import|include)\s+['\"]?/", "high", "path-include",
         "absolute-path include reads outside the template dir"),
        (r"\b(eval|exec)\s*\(", "critical", "eval-usage", "eval/exec in template context"),
        (r"\|\s*safe\b", "high", "safe-filter",
         "the safe filter disables escaping"),
        (r"\{\{.*\|.*\}\}", "low", "filter-chain", "long filter chains hide logic"),
        (r"<\?php|<%", "medium", "foreign-syntax",
         "syntax from another engine may be left unrendered"),
        (r"\.\./\.\./", "high", "path-traversal", "parent-directory traversal"),
    ]
    for pattern, severity, code, detail in checks:
        if re.search(pattern, text):
            findings.append({"severity": severity, "code": code, "detail": detail})
    order = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((order.get(f["severity"], 0) for f in findings), default=0)
    return {
        "ok": True, "engine": eng, "findings": findings,
        "verdict": ("SSTI risk — do not render untrusted input" if worst >= 3
                    else "harden before use" if worst == 2
                    else "acceptable with autoescape" if worst == 1
                    else "no obvious risk"),
        "rules": ["render user data as DATA, only templates as templates",
                  "use the sandboxed environment for any untrusted template",
                  "never let a template call into the filesystem"],
    }


def scaffold_plan(template: str = "", variables: Any = None,
                  files: Any = None) -> Dict[str, Any]:
    """Plan a Cookiecutter/Copier render: variables, files and overwrite policy."""
    name = rb.clean(template, 80)
    if not name:
        return _missing("template", {"template": "python-package",
                                     "variables": {"project_name": "demo"},
                                     "files": ["README.md", "pyproject.toml"]})
    var_map = variables if isinstance(variables, dict) else {}
    file_list = [rb.clean(f, 200) for f in _as_list(files) if rb.clean(f, 200)]
    return {
        "ok": True, "template": name, "variables": sorted(var_map),
        "files": file_list, "file_count": len(file_list),
        "steps": ["render into a staging directory first",
                  "diff against the target before writing",
                  "never overwrite without an explicit force flag",
                  "record the template version in the generated project"],
        "policy": {"overwrite": False, "backup_existing": True,
                   "dry_run_default": True},
        "verdict": "scaffold plan ready",
    }


# =========================================================================== #
# scaffolding
# =========================================================================== #
def project_scaffold_plan(kind: str = "", language: str = "",
                          tests: bool = True) -> Dict[str, Any]:
    """Plan a new project layout (cookiecutter-style) for a language."""
    flavour = rb.clean(kind or "", 40).lower()
    lang = rb.clean(language or "", 30).lower()
    if not lang:
        return _missing("language", {"kind": "package", "language": "python",
                                     "tests": True})
    layouts = {
        "python": ["pyproject.toml", "src/<pkg>/__init__.py", "tests/",
                   "README.md", ".gitignore"],
        "typescript": ["package.json", "tsconfig.json", "src/index.ts", "tests/",
                       "README.md"],
        "rust": ["Cargo.toml", "src/main.rs", "tests/", "README.md"],
        "go": ["go.mod", "main.go", "internal/", "README.md"],
    }
    base = layouts.get(lang)
    if base is None:
        return {"ok": False, "error": "unknown language %r" % lang,
                "known": sorted(layouts)}
    files = list(base)
    if not tests and "tests/" in files:
        files.remove("tests/")
    return {
        "ok": True, "kind": flavour or "package", "language": lang,
        "files": files,
        "steps": ["create the skeleton", "initialise version control",
                  "install the dev tooling", "commit the empty skeleton first"],
        "warnings": ([] if tests else ["tests disabled: leave a placeholder so "
                                       "the gate still runs"]),
        "verdict": "%d-file skeleton" % len(files),
    }


def template_var_plan(variables: Any = None, template: str = "") -> Dict[str, Any]:
    """Plan the variable contract of a scaffold template."""
    rows = [v if isinstance(v, dict) else {"name": rb.clean(v, 60)}
            for v in _as_list(variables)]
    name = rb.clean(template, 80)
    if not rows:
        return _missing("variables", {"variables": ["project_name", "author"],
                                      "template": "python-package"})
    planned, problems = [], []
    seen = set()
    for index, row in enumerate(rows, 1):
        var = rb.clean(row.get("name") or "", 60)
        if not var:
            problems.append("variable %d has no name" % index)
            continue
        if var in seen:
            problems.append("duplicate variable %s" % var)
        seen.add(var)
        planned.append({"name": var,
                        "default": row.get("default", ""),
                        "required": bool(row.get("required", True)),
                        "type": rb.clean(row.get("type") or "string", 20)})
    return {
        "ok": True, "template": name or "unnamed", "variables": planned,
        "problems": problems,
        "verdict": "variable plan ready" if not problems else "%d problem(s)" % len(problems),
    }


# =========================================================================== #
# config-format
# =========================================================================== #
def config_validate(config: Any = None, schema: Any = None) -> Dict[str, Any]:
    """Validate a config object against a JSON-schema subset (no dependency)."""
    doc = config if isinstance(config, dict) else {}
    spec = schema if isinstance(schema, dict) else {}
    # An EMPTY config is a legitimate input: it is exactly how a "missing
    # required key" case is tested.  Only a missing SCHEMA is unusable.
    if not spec:
        return _missing("schema",
                        {"config": {"port": 8080, "debug": False},
                         "schema": {"type": "object",
                                    "properties": {"port": {"type": "integer"}},
                                    "required": ["port"]}})
    props = spec.get("properties") or {}
    required = [r for r in _as_list(spec.get("required"))]
    type_map = {"string": str, "integer": int, "number": (int, float),
                "boolean": bool, "array": list, "object": dict}
    problems = []
    for key in required:
        if key not in doc:
            problems.append("missing required key: %s" % key)
    for key, value in doc.items():
        rule = props.get(key)
        if not isinstance(rule, dict):
            if spec.get("additionalProperties") is False:
                problems.append("unexpected key: %s" % key)
            continue
        expected = rb.clean(rule.get("type") or "", 20)
        want = type_map.get(expected)
        if want and not isinstance(value, want):
            problems.append("%s should be %s" % (key, expected))
            continue
        enum = rule.get("enum")
        if isinstance(enum, list) and value not in enum:
            problems.append("%s must be one of %s" % (key, enum))
        if expected in ("integer", "number") and "minimum" in rule:
            if _num(value) < _num(rule["minimum"]):
                problems.append("%s is below minimum %s" % (key, rule["minimum"]))
    return {
        "ok": True, "keys": sorted(doc), "problems": problems,
        "verdict": "valid config" if not problems else "%d problem(s)" % len(problems),
    }


def schema_diff_plan(old_schema: Any = None, new_schema: Any = None) -> Dict[str, Any]:
    """Diff two schemas into breaking vs compatible changes."""
    old = old_schema if isinstance(old_schema, dict) else {}
    new = new_schema if isinstance(new_schema, dict) else {}
    if not old or not new:
        return _missing("old_schema and new_schema",
                        {"old_schema": {"properties": {"a": {"type": "string"}},
                                        "required": ["a"]},
                         "new_schema": {"properties": {"a": {"type": "string"}},
                                        "required": []}})
    old_props = set((old.get("properties") or {}))
    new_props = set((new.get("properties") or {}))
    old_req = set(_as_list(old.get("required")))
    new_req = set(_as_list(new.get("required")))
    breaking, compatible = [], []
    for key in sorted(old_props - new_props):
        breaking.append("property removed: %s" % key)
    for key in sorted(new_req - old_req):
        breaking.append("new required property: %s" % key)
    for key in sorted(new_props - old_props):
        compatible.append("property added: %s" % key)
    for key in sorted(old_req - new_req):
        compatible.append("property no longer required: %s" % key)
    return {
        "ok": True, "breaking": breaking, "compatible": compatible,
        "verdict": ("BREAKING: major version" if breaking else "compatible: minor"),
    }


def yaml_risk_check(source: str = "") -> Dict[str, Any]:
    """Audit YAML for the real unsafe constructs (billion laughs, yaml tags)."""
    text = _text(source)
    if not text.strip():
        return _missing("source", {"source": "a: &a [1,2]\nb: *a"})
    findings = []
    checks = [
        (r"!!python/", "critical", "python-tag", "python object tags execute code"),
        (r"!!\w+/(object|new|apply)", "critical", "object-tag", "object construction tag"),
        (r"&\w+", "medium", "anchor", "anchors can blow up when expanded recursively"),
        (r"\*\w+", "medium", "alias", "aliases + anchors are the billion-laughs vector"),
        (r"^\s*\? ", "low", "complex-key", "complex mapping keys are rarely intended"),
        (r"\t", "low", "tab-indent", "tabs are not valid YAML indentation"),
    ]
    for pattern, severity, code, detail in checks:
        if re.search(pattern, text, re.M):
            findings.append({"severity": severity, "code": code, "detail": detail})
    order = {"critical": 3, "high": 2, "medium": 1, "low": 0}
    worst = max((order.get(f["severity"], 0) for f in findings), default=0)
    return {
        "ok": True, "findings": findings,
        "verdict": ("unsafe: never load this with the full loader" if worst >= 3
                    else "review anchors/aliases" if worst >= 1 else "looks safe"),
        "rules": ["use safe_load / safe_load_all, always",
                  "never construct python objects from YAML",
                  "cap the expansion depth for untrusted YAML"],
    }


# =========================================================================== #
# data-cli
# =========================================================================== #
def query_plan_cli(tool: str = "", query: str = "",
                   input_size_mb: float = 0.0) -> Dict[str, Any]:
    """Plan a data-CLI query (jq/yq/Miller/csvkit) and whether it needs streaming."""
    name = rb.clean(tool or "", 30).lower()
    text = rb.clean(query or "", 2000)
    size = max(0.0, _num(input_size_mb, 0.0))
    if not name or not text:
        return _missing("tool and query",
                        {"tool": "jq", "query": ".items[] | select(.ok)",
                         "input_size_mb": 50})
    known = {"jq": "json", "gojq": "json", "jaq": "json", "yq": "yaml",
             "fx": "json", "dasel": "data", "miller": "tabular",
             "csvkit": "csv", "xsv": "csv", "q": "sql-over-csv",
             "sqlite-utils": "sqlite", "datasette": "sqlite"}
    kind = known.get(name)
    if kind is None:
        return {"ok": False, "error": "unknown data tool %r" % name,
                "known": sorted(known)}
    streaming = size > 100
    return {
        "ok": True, "tool": name, "format": kind, "query": text,
        "input_size_mb": size, "streaming": streaming,
        "advice": (["streaming input: avoid sorting the whole file in memory"]
                   if streaming else ["small enough to load in one pass"]),
        "verdict": "streaming plan" if streaming else "single-pass plan",
    }


def csv_profile(columns: Any = None, rows: int = 0,
                delimiter: str = ",") -> Dict[str, Any]:
    """Profile a CSV header/row shape and flag the classic CSV hazards."""
    cols = [rb.clean(c, 60) for c in _as_list(columns) if rb.clean(c, 60)]
    n = max(0, _int(rows, 0))
    delim = delimiter if delimiter else ","
    if not cols or n <= 0:
        return _missing("columns and rows",
                        {"columns": ["id", "name", "amount"], "rows": 100000,
                         "delimiter": ","})
    problems = []
    if len(cols) != len({c.lower() for c in cols}):
        problems.append("duplicate column names (case-insensitive)")
    if any("," in c for c in cols):
        problems.append("a column name contains the delimiter")
    if n > 1000000:
        problems.append("over a million rows: load into a database first")
    messy = [c for c in cols if re.search(r"\s", c.strip())]
    if messy:
        problems.append("column names with whitespace: %s" % messy[:3])
    return {
        "ok": True, "columns": len(cols), "rows": n, "delimiter": delim,
        "problems": problems,
        "safe_read": {"keep_default_na": False, "dtype": "str",
                      "parse_dates": False},
        "advice": ["read every column as text first, then cast explicitly",
                   "keep zip codes/IDs as strings so leading zeros survive",
                   "check the row count after parsing (embedded newlines)"],
        "verdict": "profile ready" if not problems else "%d problem(s)" % len(problems),
    }


def json_query_plan(query: str = "", documents: int = 0) -> Dict[str, Any]:
    """Plan a jq-style query: which traversal it performs and its cost."""
    text = rb.clean(query or "", 1000)
    n = max(0, _int(documents, 0))
    if not text:
        return _missing("query", {"query": ".items[] | select(.ok) | .id",
                                  "documents": 1000})
    steps = [s.strip() for s in text.split("|") if s.strip()]
    recursive = ".." in text
    return {
        "ok": True, "query": text, "steps": len(steps),
        "documents": n, "recursive_descent": recursive,
        "advice": (["recursive descent is expensive on big documents"]
                   if recursive else ["a linear filter chain reads cleanly"]),
        "estimated_outputs": "up to %d" % n if n else "unknown",
        "verdict": "query plan ready",
    }


def table_transform_plan(operations: Any = None, rows: int = 0) -> Dict[str, Any]:
    """Plan a tabular transform chain (Miller/xsv style)."""
    ops = [rb.clean(o.get("op") if isinstance(o, dict) else o, 40)
           for o in _as_list(operations)]
    ops = [o for o in ops if o]
    n = max(0, _int(rows, 0))
    if not ops:
        return _missing("operations", {"operations": ["filter", "sort", "cut"],
                                       "rows": 100000})
    order = ["filter", "cut", "rename", "sort", "join", "aggregate"]
    known = [o for o in ops if o in order]
    unknown = [o for o in ops if o not in order]
    sorted_ops = sorted(known, key=order.index)
    return {
        "ok": True, "operations": sorted_ops, "input_rows": n,
        "unknown_operations": unknown,
        "rules": ["filter before sort, always",
                  "cut columns as early as possible to shrink the pipe",
                  "a join on unsorted data can blow memory"],
        "verdict": "transform plan ready" if not unknown else "unknown ops: %s" % unknown,
    }


# =========================================================================== #
# database-cli
# =========================================================================== #
_DRIVERS = {"postgres": "pgcli", "mysql": "mycli", "sqlite": "litecli",
            "mssql": "usql", "duckdb": "harlequin", "oracle": "usql"}


def db_session_plan(driver: str = "", database: str = "",
                    read_only: bool = True) -> Dict[str, Any]:
    """Plan a database CLI session with the safe defaults."""
    kind = rb.clean(driver or "", 20).lower()
    db = rb.clean(database or "", 200)
    if not kind:
        return _missing("driver", {"driver": "postgres", "database": "app",
                                   "read_only": True})
    cli = _DRIVERS.get(kind)
    if cli is None:
        return {"ok": False, "error": "unknown driver %r" % kind,
                "known": sorted(_DRIVERS)}
    return {
        "ok": True, "driver": kind, "database": db or "unspecified",
        "cli": cli, "read_only": bool(read_only),
        "settings": {"row_limit": 1000,
                     "statement_timeout_ms": 30000,
                     "credentials": "from the vault, never from the config file"},
        "warnings": ([] if read_only else
                     ["writable session: every statement needs review"]),
        "verdict": "read-only session" if read_only else "CAREFUL: writable session",
    }


def query_safety_check(sql: str = "", read_only: bool = True) -> Dict[str, Any]:
    """Classify a SQL statement before it runs (destructive detection)."""
    text = rb.clean(sql, 20000)
    if not text.strip():
        return _missing("sql", {"sql": "DELETE FROM users WHERE id = 1",
                                "read_only": True})
    upper = text.upper()
    statements = [s.strip() for s in text.split(";") if s.strip()]
    destructive = re.search(r"\b(DELETE|DROP|TRUNCATE|UPDATE|ALTER|GRANT|REVOKE|INSERT)\b",
                           upper)
    has_where = re.search(r"\bWHERE\b", upper)
    findings = []
    if destructive:
        findings.append(("high", "statement modifies data or schema"))
        if re.search(r"\b(DELETE|UPDATE)\b", upper) and not has_where:
            findings.append(("critical", "DELETE/UPDATE without WHERE affects every row"))
        if re.search(r"\bDROP\b", upper):
            findings.append(("critical", "DROP is irreversible"))
    if len(statements) > 1:
        findings.append(("medium", "multiple statements in one call"))
    if re.search(r"--.*$", text, re.M):
        findings.append(("low", "comments can hide a second statement"))
    blocked = bool(read_only and destructive)
    return {
        "ok": True, "statements": len(statements), "read_only": bool(read_only),
        "findings": [{"severity": s, "detail": d} for s, d in findings],
        "blocked": blocked,
        "verdict": ("blocked: write on a read-only session" if blocked
                    else "needs approval" if destructive
                    else "safe read"),
        "rules": ["always run with a WHERE on real tables",
                  "prefer a transaction you can roll back when testing",
                  "never run DDL as part of a data query"],
    }


# =========================================================================== #
# fast-serde
# =========================================================================== #
def serde_plan(records: int = 0, format: str = "json",
               schema: Any = None) -> Dict[str, Any]:
    """Plan a serialisation pass (msgspec/orjson/cattrs) and its cost."""
    n = max(0, _int(records, 0))
    if n <= 0:
        return _missing("records", {"records": 1000000, "format": "json",
                                    "schema": "record"})
    fmt = rb.clean(format or "json", 20).lower()
    kinds = {"json": 1.0, "msgpack": 0.55, "cbor": 0.6, "toml": 1.2, "yaml": 1.9}
    factor = kinds.get(fmt)
    if factor is None:
        return {"ok": False, "error": "unknown format %r" % fmt,
                "known": sorted(kinds)}
    return {
        "ok": True, "records": n, "format": fmt,
        "relative_cost": factor,
        "fastest_pick": "msgspec (structs)" if fmt in ("json", "msgpack") else "orjson",
        "advice": ["define the schema once and decode into it",
                   "decode to structs, not dicts, for hot paths",
                   "measure p99, not just the mean"],
        "verdict": "serde plan ready",
    }


def schema_migration_plan(fields: Any = None, direction: str = "up") -> Dict[str, Any]:
    """Plan a serialisation-schema migration (attrs/cattrs style)."""
    rows = [f if isinstance(f, dict) else {"name": rb.clean(f, 60)}
            for f in _as_list(fields)]
    way = rb.clean(direction or "up", 10).lower()
    if not rows:
        return _missing("fields", {"fields": [{"name": "id", "type": "int"},
                                              {"name": "email", "type": "str"}],
                                   "direction": "up"})
    problems = []
    for index, row in enumerate(rows, 1):
        if not rb.clean(row.get("name") or "", 60):
            problems.append("field %d has no name" % index)
    if way not in ("up", "down"):
        problems.append("direction must be up or down")
    return {
        "ok": True, "fields": len(rows), "direction": way,
        "steps": ["add the new field with a default",
                  "backfill in a background pass",
                  "switch readers, then writers",
                  "remove the old field in a later release"],
        "problems": problems,
        "advice": "up migrations must be safe to run while old readers are live",
        "verdict": "migration plan ready" if not problems else "%d problem(s)" % len(problems),
    }


__all__ = [
    "md_render_plan", "md_ast_audit", "md_safety_check",
    "template_plan", "template_safety_audit", "scaffold_plan",
    "project_scaffold_plan", "template_var_plan",
    "config_validate", "schema_diff_plan", "yaml_risk_check",
    "query_plan_cli", "csv_profile", "json_query_plan", "table_transform_plan",
    "db_session_plan", "query_safety_check",
    "serde_plan", "schema_migration_plan",
]
