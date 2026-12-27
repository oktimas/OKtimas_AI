"""Visual-testing / data-validation / API-spec implementations (house code).

Behind #621-#648 of Hassan's second list: Vegeta, oha, Gatling, JMeter (load —
reused from wave 5b), Storybook, BackstopJS, reg-suit (visual testing), pandera,
soda-core, frictionless, cerberus, marshmallow, attrs, cattrs, msgspec, orjson,
jsonschema, ajv, zod, valibot, arktype, typebox (data validation),
OpenAPI-Specification, openapi-generator, swagger-ui, redoc, spectral, prism
(API specs).

No rendering, no browser, no schema-library dependency: the real work is
validation logic, drift detection, lint rules and example generation over data
the caller already has.
"""
from __future__ import annotations

import hashlib
import json
import re
from typing import Any, Dict, List, Tuple

from brain import repo_bridge as rb


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, (list, tuple, set)):
        return list(value)
    return [value]


def _num(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except Exception:
        return default


# =========================================================================== #
# visual testing (Storybook, BackstopJS, reg-suit)
# =========================================================================== #
def visual_plan(pages: Any, viewports: Any = ()) -> Dict[str, Any]:
    """Plan a visual-regression matrix: pages x viewports x states."""
    targets = [rb.clean(p if not isinstance(p, dict) else (p.get("name") or p.get("path")), 200)
               for p in _as_list(pages)]
    targets = [t for t in targets if t]
    if not targets:
        return {"ok": False, "error": "pages required",
                "example": {"pages": ["/", "/pricing"], "viewports": ["desktop", "mobile"]}}
    sizes = {"desktop": "1440x900", "tablet": "834x1112", "mobile": "390x844"}
    chosen = [rb.clean(v, 20).lower() for v in _as_list(viewports)] or list(sizes)
    matrix = [{"page": page, "viewport": vp, "size": sizes.get(vp, "custom")}
              for page in targets for vp in chosen]
    return {"ok": True, "pages": len(targets), "viewports": chosen,
            "screenshots": len(matrix), "matrix": matrix[:60],
            "states": ["default", "empty", "loading", "error", "long content"],
            "policy": "compare against a committed baseline; review every diff, never auto-accept",
            "noise_control": "freeze animations, hide carets, mask avatars/ads, fixed font stack",
            "verdict": "%d screenshot(s) to baseline" % len(matrix)}


def snapshot_policy(stories: Any) -> Dict[str, Any]:
    """Story/snapshot inventory: baselines needed, update rules, flake sources."""
    rows = []
    for item in _as_list(stories):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("id"), 160),
                         "kind": rb.clean(item.get("kind") or "component", 40),
                         "dynamic": bool(item.get("dynamic"))})
        else:
            rows.append({"name": rb.clean(item, 160), "kind": "component", "dynamic": False})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "stories required",
                "example": {"stories": [{"name": "Button/primary"}]}}
    risky = [r["name"] for r in rows if r["dynamic"]]
    return {"ok": True, "stories": len(rows), "baselines_needed": len(rows),
            "dynamic_stories": risky,
            "update_rule": "baselines change only in a dedicated PR with screenshots attached",
            "flake_sources": ["animations", "random ids", "timestamps", "webfonts loading late"],
            "ci": "run headless, fixed viewport + device scale factor 1",
            "verdict": "policy ready" if not risky else "stabilise %d dynamic story(ies)" % len(risky)}


def visual_diff_check(before: Any, after: Any, tolerance_pct: float = 0.1) -> Dict[str, Any]:
    """Compare two render records (hash + pixel stats) and decide pass/fail."""
    old, new = (before if isinstance(before, dict) else {}), (after if isinstance(after, dict) else {})
    if not old or not new:
        return {"ok": False, "error": "before and after render records required",
                "example": {"before": {"width": 1440, "height": 900, "pixels": 1296000,
                                       "diff_pixels": 0},
                            "after": {"width": 1440, "height": 900, "pixels": 1296000,
                                      "diff_pixels": 400}}}
    width_ok = old.get("width") == new.get("width")
    height_ok = old.get("height") == new.get("height")
    total = _num(new.get("pixels") or old.get("pixels"), 0.0)
    diff = _num(new.get("diff_pixels"), 0.0)
    ratio = (diff / total * 100.0) if total else 0.0
    tol = max(0.0, _num(tolerance_pct, 0.1))
    changed = ratio > tol or not width_ok or not height_ok
    return {"ok": True, "identical": not changed,
            "size_match": width_ok and height_ok,
            "diff_pixels": int(diff), "diff_pct": round(ratio, 4), "tolerance_pct": tol,
            "verdict": ("layout changed" if not (width_ok and height_ok) else
                        "visual change %.2f%%" % ratio if changed else "match")}


# =========================================================================== #
# data validation (pandera, soda-core, frictionless, cerberus, marshmallow,
#                  attrs, cattrs, msgspec, orjson, jsonschema, ajv, zod, …)
# =========================================================================== #
_TYPES = {
    "str": (str,), "string": (str,), "int": (int,), "integer": (int,),
    "float": (int, float), "number": (int, float), "bool": (bool,),
    "boolean": (bool,), "list": (list, tuple), "array": (list, tuple),
    "dict": (dict,), "object": (dict,),
}


def schema_check(records: Any, schema: Any) -> Dict[str, Any]:
    """Validate records against a field schema (type, required, range, pattern, enum)."""
    rows = [r for r in _as_list(records) if isinstance(r, dict)]
    spec = schema if isinstance(schema, dict) else {}
    if not rows or not spec:
        return {"ok": False, "error": "records and schema required",
                "example": {"records": [{"id": 1, "name": "a"}],
                            "schema": {"id": {"type": "int", "required": True},
                                       "name": {"type": "str", "min_len": 1}}}}
    errors: List[Dict[str, Any]] = []
    per_field: Dict[str, int] = {}
    for index, row in enumerate(rows):
        for field, rule in spec.items():
            rule = rule if isinstance(rule, dict) else {"type": str(rule)}
            present = field in row and row[field] is not None
            if rule.get("required") and not present:
                errors.append({"row": index, "field": field, "issue": "missing required"})
                per_field[field] = per_field.get(field, 0) + 1
                continue
            if not present:
                continue
            value = row[field]
            expected = str(rule.get("type") or "").lower()
            if expected:
                allowed = _TYPES.get(expected)
                if allowed and not isinstance(value, allowed):
                    errors.append({"row": index, "field": field, "issue": "wrong type",
                                   "got": type(value).__name__})
                    per_field[field] = per_field.get(field, 0) + 1
                    continue
            if isinstance(value, (int, float)):
                if rule.get("min") is not None and value < float(rule["min"]):
                    errors.append({"row": index, "field": field, "issue": "below min",
                                   "value": value})
                    per_field[field] = per_field.get(field, 0) + 1
                if rule.get("max") is not None and value > float(rule["max"]):
                    errors.append({"row": index, "field": field, "issue": "above max",
                                   "value": value})
                    per_field[field] = per_field.get(field, 0) + 1
            if isinstance(value, str):
                if rule.get("min_len") is not None and len(value) < int(rule["min_len"]):
                    errors.append({"row": index, "field": field, "issue": "too short"})
                    per_field[field] = per_field.get(field, 0) + 1
                if rule.get("max_len") is not None and len(value) > int(rule["max_len"]):
                    errors.append({"row": index, "field": field, "issue": "too long"})
                    per_field[field] = per_field.get(field, 0) + 1
                if rule.get("pattern"):
                    try:
                        if not re.search(str(rule["pattern"]), value):
                            errors.append({"row": index, "field": field,
                                           "issue": "pattern mismatch"})
                            per_field[field] = per_field.get(field, 0) + 1
                    except re.error:
                        pass
            if rule.get("enum") and value not in _as_list(rule["enum"]):
                errors.append({"row": index, "field": field, "issue": "not in enum",
                               "value": value})
                per_field[field] = per_field.get(field, 0) + 1
    error_rate = len(errors) / max(1, len(rows) * len(spec))
    return {"ok": True, "valid": not errors, "records": len(rows), "fields": len(spec),
            "errors": errors[:60], "error_count": len(errors),
            "worst_fields": sorted(per_field.items(), key=lambda kv: -kv[1])[:10],
            "error_rate": round(error_rate, 4),
            "verdict": "valid" if not errors else "%d violation(s) — reject the batch" % len(errors)}


def coerce_plan(fields: Any) -> Dict[str, Any]:
    """Plan type coercion for messy input fields."""
    rows = []
    for item in _as_list(fields):
        if isinstance(item, dict):
            rows.append({"name": rb.clean(item.get("name") or item.get("field"), 60),
                         "source": rb.clean(item.get("type") or item.get("source"), 40).lower(),
                         "target": rb.clean(item.get("target"), 40).lower()})
        else:
            rows.append({"name": rb.clean(item, 60), "source": "str", "target": "auto"})
    rows = [r for r in rows if r["name"]]
    if not rows:
        return {"ok": False, "error": "fields required",
                "example": {"fields": [{"name": "created_at", "source": "str",
                                        "target": "datetime"}]}}
    recipes = {
        ("str", "int"): "strip spaces/thousand separators, reject non-digits, default None",
        ("str", "float"): "replace ',' with '.', strip currency symbols, guard NaN",
        ("str", "datetime"): "try ISO-8601 first, then day-first, else fail loudly",
        ("str", "bool"): "accept true/1/yes/on (case-insensitive), else False only if explicit",
        ("str", "enum"): "lowercase + trim before mapping; unknown -> quarantine row",
        ("int", "str"): "safe format, no scientific notation",
        ("float", "int"): "round half-even, keep the original for audit",
    }
    plan = []
    for row in rows:
        target = row["target"] if row["target"] not in ("", "auto") else (
            "float" if "amount" in row["name"] or "price" in row["name"] else
            "datetime" if any(w in row["name"] for w in ("date", "_at", "time")) else
            "int" if row["name"].endswith("_id") or row["name"] == "id" else "str")
        recipe = recipes.get((row["source"], target)) or "explicit parse with a recorded error"
        plan.append({"field": row["name"], "from": row["source"], "to": target,
                     "recipe": recipe,
                     "on_error": "quarantine the row, never silently coerce"})
    return {"ok": True, "fields": len(plan), "plan": plan,
            "order": "coerce -> validate -> then load (never twice)",
            "verdict": "coercion plan ready"}


def quality_rules(data: Any, rules: Any = ()) -> Dict[str, Any]:
    """Data-quality rule evaluation (nulls, duplicates, range, freshness)."""
    rows = [r for r in _as_list(data) if isinstance(r, dict)]
    if not rows:
        return {"ok": False, "error": "records required",
                "example": {"records": [{"id": 1, "email": "a@b.c"}]}}
    spec = [r for r in _as_list(rules) if isinstance(r, dict)] or [
        {"rule": "no_nulls", "fields": list(rows[0].keys())},
        {"rule": "unique", "fields": [k for k in ("id", "email") if k in rows[0]]},
    ]
    violations: List[Dict[str, Any]] = []
    for rule in spec:
        kind = rb.clean(rule.get("rule"), 40).lower()
        fields = [rb.clean(f, 60) for f in _as_list(rule.get("fields"))]
        if kind == "no_nulls":
            for index, row in enumerate(rows):
                for field in fields:
                    if row.get(field) in (None, ""):
                        violations.append({"rule": kind, "row": index, "field": field})
        elif kind == "unique":
            for field in fields:
                seen = {}
                for index, row in enumerate(rows):
                    value = row.get(field)
                    if value in seen:
                        violations.append({"rule": kind, "row": index, "field": field,
                                           "duplicate_of": seen[value]})
                    else:
                        seen[value] = index
        elif kind == "range":
            field = fields[0] if fields else ""
            low = _num(rule.get("min"), float("-inf"))
            high = _num(rule.get("max"), float("inf"))
            for index, row in enumerate(rows):
                value = row.get(field)
                if isinstance(value, (int, float)) and not (low <= value <= high):
                    violations.append({"rule": kind, "row": index, "field": field,
                                       "value": value})
    total_checks = max(1, len(rows) * max(1, len(spec)))
    return {"ok": True, "passed": not violations, "records": len(rows), "rules": len(spec),
            "violations": violations[:60], "violation_count": len(violations),
            "pass_rate": round(1 - len(violations) / total_checks, 4),
            "verdict": "pass" if not violations else "%d violation(s)" % len(violations)}


_TYPE_TARGETS = {
    "python": "@dataclass with typed fields", "typescript": "type/interface declaration",
    "jsonschema": "JSON Schema object", "zod": "z.object({...})", "rust": "struct with serde",
    "go": "struct with json tags",
}


def type_map(schema: Any, targets: Any = ()) -> Dict[str, Any]:
    """Map one field schema onto several languages' type systems (plan only)."""
    spec = schema if isinstance(schema, dict) else {}
    if not spec:
        return {"ok": False, "error": "schema required",
                "example": {"schema": {"id": {"type": "int"}, "name": {"type": "str"}}}}
    langs = [rb.clean(t, 20).lower() for t in _as_list(targets)] or ["python", "typescript"]
    py = {"int": "int", "integer": "int", "float": "float", "number": "float",
          "str": "str", "string": "str", "bool": "bool", "boolean": "bool",
          "list": "list[Any]", "array": "list[Any]", "dict": "dict[str, Any]",
          "object": "dict[str, Any]"}
    ts = {"int": "number", "integer": "number", "float": "number", "number": "number",
          "str": "string", "string": "string", "bool": "boolean", "boolean": "boolean",
          "list": "unknown[]", "array": "unknown[]", "dict": "Record<string, unknown>",
          "object": "Record<string, unknown>"}
    out: Dict[str, Dict[str, str]] = {lang: {} for lang in langs}
    for field, rule in spec.items():
        rule = rule if isinstance(rule, dict) else {"type": str(rule)}
        kind = str(rule.get("type") or "any").lower()
        optional = not rule.get("required")
        for lang in langs:
            if lang == "python":
                out[lang][field] = "%s | None" % py.get(kind, "Any") if optional else py.get(kind, "Any")
            elif lang in ("typescript", "zod"):
                out[lang][field] = "%s%s" % (ts.get(kind, "unknown"), " | undefined" if optional else "")
            elif lang == "jsonschema":
                out[lang][field] = "%s%s" % (kind, " (optional)" if optional else "")
            elif lang == "rust":
                out[lang][field] = {"int": "i64", "float": "f64", "str": "String",
                                    "bool": "bool"}.get(kind, "serde_json::Value")
            elif lang == "go":
                out[lang][field] = {"int": "int64", "float": "float64", "str": "string",
                                    "bool": "bool"}.get(kind, "any")
    return {"ok": True, "fields": len(spec), "targets": langs, "types": out,
            "hint": {lang: _TYPE_TARGETS.get(lang, "custom") for lang in langs},
            "verdict": "type map ready"}


# =========================================================================== #
# API specs (OpenAPI, openapi-generator, swagger-ui, redoc, spectral, prism)
# =========================================================================== #
def spec_lint(spec_doc: Any) -> Dict[str, Any]:
    """Lint an OpenAPI-style spec: naming, descriptions, errors, examples."""
    data = spec_doc if isinstance(spec_doc, dict) else {}
    if not data:
        return {"ok": False, "error": "spec object required",
                "example": {"spec": {"openapi": "3.1.0",
                                     "paths": {"/items": {"get": {"operationId": "listItems"}}}}}}
    paths = data.get("paths") or {}
    if not isinstance(paths, dict) or not paths:
        return {"ok": False, "error": "spec.paths required"}
    findings: List[Dict[str, Any]] = []
    operations = 0
    for path, methods in paths.items():
        if not path.startswith("/"):
            findings.append({"rule": "path-format", "path": path,
                             "issue": "path must start with '/'"})
        for method, operation in (methods or {}).items():
            if method.lower() not in ("get", "post", "put", "patch", "delete", "head", "options"):
                continue
            operations += 1
            op = operation if isinstance(operation, dict) else {}
            if not op.get("operationId"):
                findings.append({"rule": "operation-id", "path": path, "method": method,
                                 "issue": "missing operationId"})
            if not op.get("summary") and not op.get("description"):
                findings.append({"rule": "description", "path": path, "method": method,
                                 "issue": "no summary/description"})
            responses = op.get("responses") or {}
            if not any(str(code).startswith("4") or str(code).startswith("5")
                       for code in responses):
                findings.append({"rule": "error-responses", "path": path, "method": method,
                                 "issue": "no error responses documented"})
            if method.lower() == "post" and not op.get("requestBody"):
                findings.append({"rule": "request-body", "path": path, "method": method,
                                 "issue": "POST without requestBody"})
    has_version = str(data.get("openapi") or "").startswith("3")
    if not has_version:
        findings.append({"rule": "version", "issue": "openapi 3.x field missing"})
    if not data.get("info", {}).get("version"):
        findings.append({"rule": "info-version", "issue": "info.version missing"})
    return {"ok": True, "clean": not findings, "paths": len(paths), "operations": operations,
            "findings": findings[:60], "finding_count": len(findings),
            "verdict": "lint clean" if not findings else "%d finding(s)" % len(findings)}


def codegen_plan(spec_meta: Any, targets: Any = ()) -> Dict[str, Any]:
    """Plan client/server code generation from a spec."""
    meta = spec_meta if isinstance(spec_meta, dict) else {}
    langs = [rb.clean(t, 30).lower() for t in _as_list(targets)] or ["python", "typescript"]
    paths = int(meta.get("paths") or 0)
    operations = int(meta.get("operations") or paths)
    if not paths and not operations:
        return {"ok": False, "error": "spec metadata required",
                "example": {"spec_meta": {"paths": 24, "operations": 40},
                            "targets": ["python", "typescript"]}}
    plan = []
    for lang in langs:
        plan.append({"language": lang,
                     "artifacts": ["typed client", "models", "server stubs"],
                     "generator": "openapi-generator" if lang not in ("typescript",) else
                                  "openapi-generator (typescript-fetch)",
                     "config": {"useOptionalNullable": "true", "strictSpec": "true"},
                     "check": "compile the generated code in CI, never hand-edit it"})
    return {"ok": True, "paths": paths, "operations": operations, "targets": langs,
            "plan": plan, "effort_hours": round(operations * 0.1 + len(langs) * 2, 1),
            "verdict": "%d operation(s) across %d language(s)" % (operations, len(langs))}


def doc_site_plan(spec_meta: Any) -> Dict[str, Any]:
    """Plan a rendered API docs site (swagger-ui / redoc) with auth samples."""
    meta = spec_meta if isinstance(spec_meta, dict) else {}
    paths = int(meta.get("paths") or 0)
    has_auth = bool(meta.get("auth"))
    if not paths:
        return {"ok": False, "error": "spec metadata required",
                "example": {"spec_meta": {"paths": 24, "auth": True}}}
    return {"ok": True, "paths": paths,
            "renderers": {"swagger-ui": "'try it out' console included",
                          "redoc": "clean three-panel reference, better for reading"},
            "require": ["one sentence per operation", "a real example per schema",
                        "error catalogue with status codes", "auth section with a token sample"],
            "auth_samples": bool(has_auth),
            "hosting": "static files behind the same proxy as the API",
            "verdict": "docs plan ready"}


def mock_from_spec(schema: Any) -> Dict[str, Any]:
    """Generate an example payload from a JSON-schema-style definition."""
    spec = schema if isinstance(schema, dict) else {}
    if not spec:
        return {"ok": False, "error": "schema required",
                "example": {"schema": {"type": "object",
                                       "properties": {"id": {"type": "integer"}}}}}

    def _sample(node: Any, depth: int = 0) -> Any:
        if depth > 6 or not isinstance(node, dict):
            return None
        kind = str(node.get("type") or ("object" if node.get("properties") else "")).lower()
        if "example" in node:
            return node["example"]
        if "default" in node:
            return node["default"]
        if "enum" in node and _as_list(node["enum"]):
            return _as_list(node["enum"])[0]
        if kind == "object" or node.get("properties"):
            props = node.get("properties") or {}
            return {key: _sample(value, depth + 1) for key, value in props.items()}
        if kind == "array":
            item = node.get("items") or {"type": "string"}
            return [_sample(item, depth + 1)]
        if kind in ("integer", "number"):
            return int(node.get("minimum") or 0)
        if kind == "boolean":
            return True
        if kind == "string":
            fmt = str(node.get("format") or "")
            return {"date-time": "2026-01-01T00:00:00Z", "date": "2026-01-01",
                    "email": "user@example.com", "uuid": "00000000-0000-0000-0000-000000000000",
                    "uri": "https://example.com"}.get(fmt, "string")
        return None

    sample = _sample(spec)
    return {"ok": True, "example": sample,
            "types_seen": sorted({str(v.get("type")) for v in
                                  (spec.get("properties") or {}).values()
                                  if isinstance(v, dict)}),
            "note": "byte-for-byte reproducible; use it as the mock body",
            "verdict": "example generated"}


__all__ = ["visual_plan", "snapshot_policy", "visual_diff_check",
           "schema_check", "coerce_plan", "quality_rules", "type_map",
           "spec_lint", "codegen_plan", "doc_site_plan", "mock_from_spec"]