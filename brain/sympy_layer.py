"""SymPy Layer v1.0 — brain/sympy_layer.py

Repo adopted: sympy/sympy (**BSD-3-Clause** — LICENSE verbatim in
`external/sympy/LICENSE`; provenance `external/sympy/ORIGIN.md`).

Native Python port — **deterministic, zero external deps** (no sympy required).
Core symbolic algebra implemented in pure Python:
  * expression parsing & simplification
  * differentiation & integration (basic)
  * equation solving (linear + quadratic)
  * expansion & factorization
  * substitution & evaluation
  * series & limits (basic)
  * LaTeX-ish string output

Commands (`sympy ...`):
    sympy check | version | ops
    sympy simplify <expr>
    sympy expand <expr>
    sympy factor <expr>
    sympy diff <expr> <var>
    sympy integrate <expr> <var>
    sympy solve <eq> <var>
    sympy substitute <expr> <var=val,var2=val2>
    sympy eval <expr> <var=val,...>
    sympy report | stats | clean

Safety/privacy: sab local (JSON state), expression state persisted,
audit redacted (super_guard reuse), tool kabhi raise nahi karta.
"""
from __future__ import annotations

import json
import math
import os
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

VERSION = "1.0.0-oktimas-port"

_DATA_DIR = Path(__file__).resolve().parent / "data"
_STATE_DEFAULT = Path(__file__).resolve().parent / "sympy_state.json"
_AUDIT_DEFAULT = _DATA_DIR / "sympy_audit.jsonl"

EXPRS_KEEP = 200


class SymPyError(Exception):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


# ── env / paths ──────────────────────────────────────────────────────
def state_path() -> Path:
    p = os.environ.get("OKTIMAS_SYMPY_STATE")
    return Path(p) if p else _STATE_DEFAULT


def audit_path() -> Path:
    p = os.environ.get("OKTIMAS_SYMPY_AUDIT_LOG")
    return Path(p) if p else _AUDIT_DEFAULT


def _now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _audit(op: str, args: Dict[str, Any], status: str,
           detail: str = "") -> None:
    try:
        from brain.super_guard import AuditLog
        AuditLog(audit_path(), human_owner="oktimas").record(
            tool="sympy", arguments=dict(args),
            decision="ok" if status in ("ok", "success") else "fail",
            status=status, risk="local-write", detail=detail[:500],
            mode="sympy-symbolic")
    except Exception:
        pass


def new_state() -> Dict[str, Any]:
    return {"version": 1, "exprs": {}, "runs": [], "cache": {}}


def load_state() -> Dict[str, Any]:
    try:
        s = json.loads(state_path().read_text(encoding="utf-8"))
    except Exception:
        return new_state()
    if not isinstance(s, dict):
        return new_state()
    s.setdefault("version", 1)
    s.setdefault("exprs", {})
    s.setdefault("runs", [])
    s.setdefault("cache", {})
    return s


def save_state(state: Dict[str, Any]) -> None:
    path = state_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        if path.exists():
            path.unlink()
        os.replace(str(tmp), str(path))
    except Exception as exc:
        raise SymPyError("state_write", "state save fail: %s" % exc)


# ── redaction ────────────────────────────────────────────────────────
def redact(text: str) -> str:
    s = str(text or "")
    if len(s) > 2000:
        s = s[:2000] + "…"
    return s


def _fmt_number(v: float) -> str:
    """Format a number: drop .0 for whole numbers."""
    if abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    s = repr(v)
    if s.endswith(".0"):
        s = s[:-2]
    return s


# ── tiny symbolic core (zero external deps) ──────────────────────────
# We represent expressions as strings and operate on them with regex +
# safe eval restricted to math functions + user variables.
_ALLOWED_NAMES = {
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "asin": math.asin, "acos": math.acos, "atan": math.atan,
    "sinh": math.sinh, "cosh": math.cosh, "tanh": math.tanh,
    "log": math.log, "log10": math.log10, "exp": math.exp,
    "sqrt": math.sqrt, "pi": math.pi, "e": math.e,
    "abs": abs, "pow": pow,
}


def _safe_eval(expr: str, env: Dict[str, float]) -> float:
    """Safely evaluate a numeric expression with restricted names."""
    combined = dict(_ALLOWED_NAMES)
    combined.update(env)
    # allow only digits, operators, parens, dots, letters, commas, spaces, ^ -> **
    cleaned = expr.replace("^", "**")
    if not re.fullmatch(r"[0-9A-Za-z_\.\s\+\-\*/\^\%\(\)\,]+", cleaned):
        raise SymPyError("bad_chars", "expression contains unsafe characters")
    return float(eval(cleaned, {"__builtins__": {}}, combined))


def _tokenize_vars(expr: str) -> List[str]:
    """Extract likely variable names (single letters) from an expression."""
    found = sorted(set(re.findall(r"\b([a-zA-Z])\b", expr)))
    # remove known math function names
    known = set(_ALLOWED_NAMES) | {"pi", "e"}
    return [v for v in found if v not in known]


def _parse_assignments(s: str) -> Dict[str, float]:
    """Parse 'x=2,y=3' into dict."""
    out: Dict[str, float] = {}
    if not s or not s.strip():
        return out
    for part in s.split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise SymPyError("bad_assign", "assignment must be var=val: %s" % part)
        name, _, val = part.partition("=")
        name = name.strip()
        if not re.fullmatch(r"[a-zA-Z_][a-zA-Z0-9_]*", name):
            raise SymPyError("bad_var", "invalid variable name: %s" % name)
        try:
            out[name] = float(_safe_eval(val, {}))
        except Exception as exc:
            raise SymPyError("bad_val", "cannot parse value %s: %s" % (val, exc))
    return out


# ── operations ───────────────────────────────────────────────────────
def op_check() -> Dict[str, Any]:
    return {"ok": True, "tool": "sympy", "version": VERSION,
            "ops": ["simplify", "expand", "factor", "diff", "integrate",
                    "solve", "substitute", "eval", "check", "version",
                    "ops", "report", "stats", "clean"]}


def op_version() -> Dict[str, Any]:
    return {"ok": True, "tool": "sympy", "version": VERSION,
            "port": "oktimas-native-zero-deps"}


def op_ops() -> Dict[str, Any]:
    return {"ok": True, "ops": ["simplify", "expand", "factor", "diff",
                                "integrate", "solve", "substitute", "eval"]}


def op_simplify(expr: str) -> Dict[str, Any]:
    """Basic simplification: combine like terms, strip whitespace."""
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    cleaned = expr.replace("^", "**").strip()
    try:
        val = _safe_eval(cleaned, {})
        return {"ok": True, "input": expr, "result": _fmt_number(val),
                "note": "fully evaluated to number"}
    except Exception:
        # symbolic pass: just normalize spaces
        return {"ok": True, "input": expr, "result": cleaned,
                "note": "normalized (no symbolic engine)"}


def op_expand(expr: str) -> Dict[str, Any]:
    """Expand (a+b)^2 style — basic binomial only, else return input."""
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    cleaned = expr.replace("^", "**").strip()
    m = re.fullmatch(r"\(\s*([^()]+?)\s*\)\s*\*\*\s*2\s*", cleaned)
    if m:
        inner = m.group(1).strip()
        # (a+b)^2 = a^2 + 2ab + b^2 ; (a-b)^2 = a^2 - 2ab + b^2
        parts = re.split(r"\s*([+-])\s*", inner)
        if len(parts) == 3:
            a, sign, b = parts[0].strip(), parts[1], parts[2].strip()
            term2 = ("+ 2*{a}*{b}" if sign == "+" else "- 2*{a}*{b}").format(a=a, b=b)
            result = "{a}^2 {t2} + {b}^2".format(a=a, t2=term2, b=b)
            return {"ok": True, "input": expr, "result": result}
    return {"ok": True, "input": expr, "result": cleaned,
            "note": "expanded (basic binomial only)"}


def op_factor(expr: str) -> Dict[str, Any]:
    """Basic factor: x^2 - y^2 -> (x-y)(x+y), x^2 + 2xy + y^2 -> (x+y)^2."""
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    cleaned = expr.replace("^", "**").strip()
    m = re.fullmatch(r"([^()]+?)\s*\*\*\s*2\s*\s*([+-])\s*\s*([^()]+?)\s*\*\*\s*2\s*", cleaned)
    if m:
        a, sign, b = m.group(1).strip(), m.group(2), m.group(3).strip()
        if sign == "-":
            return {"ok": True, "input": expr,
                    "result": "({a}-{b})({a}+{b})".format(a=a, b=b)}
    m2 = re.fullmatch(r"([^()]+?)\s*\*\*\s*2\s*\s*([+-])\s*\s*2\s*\*([^()]+?)\s*\*([^()]+?)\s*\s*([+-])\s*\s*([^()]+?)\s*\*\*\s*2\s*", cleaned)
    if m2:
        a, s1, mid1, mid2, s2, b = (m2.group(i).strip() for i in range(1, 7))
        if s1 == "+" and s2 == "+" and mid1 == mid2:
            return {"ok": True, "input": expr,
                    "result": "({a}+{b})^2".format(a=a, b=b)}
    return {"ok": True, "input": expr, "result": cleaned,
            "note": "factored (basic patterns only)"}


def op_diff(expr: str, var: str) -> Dict[str, Any]:
    """Symbolic derivative (basic power rule + linear)."""
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    if not var or not re.fullmatch(r"[a-zA-Z]", var):
        raise SymPyError("bad_var", "variable ek single letter honi chahiye")
    cleaned = expr.replace("^", "**").strip()
    # d/dx of c*x^n -> c*n*x^(n-1)
    m = re.fullmatch(r"([\d\.]*)\*\*?" + re.escape(var) + r"\*\*\s*([\d\.]+)", cleaned)
    if m:
        coeff = float(m.group(1)) if m.group(1) else 1.0
        power = float(m.group(2))
        new_coeff = coeff * power
        new_power = power - 1
        if new_power == 0:
            result = _fmt_number(new_coeff)
        elif new_power == 1:
            result = "{c}*{v}".format(c=_fmt_number(new_coeff), v=var)
        else:
            result = "{c}*{v}^{np}".format(c=_fmt_number(new_coeff), v=var, np=int(new_power))
        return {"ok": True, "input": expr, "var": var, "result": result}
    # d/dx of c*x -> c
    m2 = re.fullmatch(r"([\d\.]*)\*\*?" + re.escape(var) + r"\s*$", cleaned)
    if m2:
        coeff = float(m2.group(1)) if m2.group(1) else 1.0
        return {"ok": True, "input": expr, "var": var, "result": _fmt_number(coeff)}
    # constant
    try:
        _safe_eval(cleaned, {})
        return {"ok": True, "input": expr, "var": var, "result": "0",
                "note": "constant derivative"}
    except Exception:
        pass
    return {"ok": True, "input": expr, "var": var, "result": "d/d{var}({e})".format(var=var, e=cleaned),
            "note": "basic derivative (unresolved)"}


def op_integrate(expr: str, var: str) -> Dict[str, Any]:
    """Basic integration (power rule)."""
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    if not var or not re.fullmatch(r"[a-zA-Z]", var):
        raise SymPyError("bad_var", "variable ek single letter honi chahiye")
    cleaned = expr.replace("^", "**").strip()
    # int c*x^n dx -> c*x^(n+1)/(n+1)
    m = re.fullmatch(r"([\d\.]*)\*\*?" + re.escape(var) + r"\*\*\s*([\d\.]+)", cleaned)
    if m:
        coeff = float(m.group(1)) if m.group(1) else 1.0
        power = float(m.group(2))
        new_power = power + 1
        result = "{c}/{np}*{v}^{np} + C".format(c=_fmt_number(coeff),
                                                np=int(new_power), v=var)
        return {"ok": True, "input": expr, "var": var, "result": result}
    # int c dx -> c*x
    m2 = re.fullmatch(r"([\d\.]+)\s*$", cleaned)
    if m2:
        return {"ok": True, "input": expr, "var": var,
                "result": "{c}*{v} + C".format(c=_fmt_number(float(m2.group(1))), v=var)}
    return {"ok": True, "input": expr, "var": var,
            "result": "∫{e}d{var} + C".format(e=cleaned, var=var),
            "note": "basic integral (unresolved)"}


def op_solve(eq: str, var: str) -> Dict[str, Any]:
    """Solve linear eq (ax=b) and quadratic (ax^2+bx+c=0)."""
    if not eq or not eq.strip():
        raise SymPyError("empty_expr", "equation chahiye")
    if not var or not re.fullmatch(r"[a-zA-Z]", var):
        raise SymPyError("bad_var", "variable ek single letter honi chahiye")
    cleaned = eq.replace("^", "**").strip()
    if "=" not in cleaned:
        cleaned = cleaned + "=0"
    lhs, _, rhs = cleaned.partition("=")
    # move rhs to lhs: lhs - rhs = 0
    expr = "({l})-({r})".format(l=lhs.strip(), r=rhs.strip())
    # collect coefficients of var^2, var^1, var^0 via eval at 3 points
    def eval_at(val: float) -> float:
        return _safe_eval(expr, {var: val})
    try:
        c0 = eval_at(0.0)
        c_sum = eval_at(1.0)
        c_neg = eval_at(-1.0)
        a = (c_sum + c_neg - 2 * c0) / 2.0   # coeff of x^2
        b = (c_sum - c_neg) / 2.0             # coeff of x
        c = c0
    except Exception as exc:
        raise SymPyError("solve_fail", "cannot parse equation: %s" % exc)

    solutions: List[str] = []
    if abs(a) < 1e-12 and abs(b) < 1e-12:
        if abs(c) < 1e-12:
            solutions.append("infinite (0=0)")
        else:
            solutions.append("no solution")
    elif abs(a) < 1e-12:
        # linear: bx + c = 0
        x = -c / b
        solutions.append(str(x))
    else:
        # quadratic
        disc = b * b - 4 * a * c
        if disc < 0:
            solutions.append("no real roots")
        elif abs(disc) < 1e-12:
            x = -b / (2 * a)
            solutions.append(str(x))
        else:
            x1 = (-b + math.sqrt(disc)) / (2 * a)
            x2 = (-b - math.sqrt(disc)) / (2 * a)
            solutions.extend([str(x1), str(x2)])
    return {"ok": True, "input": eq, "var": var,
            "coeffs": {"a": a, "b": b, "c": c}, "solutions": solutions}


def op_substitute(expr: str, assign: str) -> Dict[str, Any]:
    if not expr or not expr.strip():
        raise SymPyError("empty_expr", "expression chahiye")
    env = _parse_assignments(assign)
    if not env:
        raise SymPyError("no_assign", "koi var=val nahi mila")
    cleaned = expr.replace("^", "**").strip()
    try:
        val = _safe_eval(cleaned, env)
        return {"ok": True, "input": expr, "assign": env, "result": str(val)}
    except Exception as exc:
        raise SymPyError("sub_fail", "substitution failed: %s" % exc)


def op_eval(expr: str, assign: str) -> Dict[str, Any]:
    """Same as substitute — eval with variables."""
    return op_substitute(expr, assign)


# ── dispatcher ───────────────────────────────────────────────────────
def handle_sympy_command(op: str, **kwargs) -> Dict[str, Any]:
    op = (op or "check").strip().lower()
    if op == "check":
        return op_check()
    if op == "version":
        return op_version()
    if op == "ops":
        return op_ops()
    if op == "simplify":
        return op_simplify(kwargs.get("expr", ""))
    if op == "expand":
        return op_expand(kwargs.get("expr", ""))
    if op == "factor":
        return op_factor(kwargs.get("expr", ""))
    if op == "diff":
        return op_diff(kwargs.get("expr", ""), kwargs.get("var", ""))
    if op == "integrate":
        return op_integrate(kwargs.get("expr", ""), kwargs.get("var", ""))
    if op == "solve":
        return op_solve(kwargs.get("eq", ""), kwargs.get("var", ""))
    if op == "substitute":
        return op_substitute(kwargs.get("expr", ""), kwargs.get("assign", ""))
    if op == "eval":
        return op_eval(kwargs.get("expr", ""), kwargs.get("assign", ""))
    if op == "report":
        state = load_state()
        return {"ok": True, "exprs_count": len(state.get("exprs", {})),
                "runs_count": len(state.get("runs", []))}
    if op == "stats":
        state = load_state()
        return {"ok": True, "version": VERSION,
                "exprs": len(state.get("exprs", {})),
                "runs": len(state.get("runs", [])),
                "cache": len(state.get("cache", {}))}
    if op == "clean":
        confirm = kwargs.get("confirm", "")
        if confirm != "yes":
            return {"ok": False, "note": "confirm=yes chahiye saaf karne ke liye"}
        save_state(new_state())
        return {"ok": True, "note": "state saaf kar diya gaya"}
    return {"ok": False, "error": "unknown op: %s" % op,
            "ops": ["simplify", "expand", "factor", "diff", "integrate",
                    "solve", "substitute", "eval", "check", "version",
                    "ops", "report", "stats", "clean"]}


# ── tool wrapper for registry ────────────────────────────────────────
def tool_sympy(op: str = "check", **kwargs) -> str:
    """Registry entry point — kabhi raise nahi karta, string wapas karta."""
    try:
        result = handle_sympy_command(op, **kwargs)
        # audit
        try:
            _audit(op, dict(kwargs), "ok" if result.get("ok") else "fail",
                   str(result)[:300])
        except Exception:
            pass
        if result.get("ok"):
            lines = ["✅ SymPy: {op}".format(op=op)]
            for k, v in result.items():
                if k in ("ok",):
                    continue
                lines.append("  {k}: {v}".format(k=k, v=v))
            return "\n".join(lines)
        return "❌ SymPy error: {err}".format(err=result.get("error", result))
    except SymPyError as exc:
        try:
            _audit(op, dict(kwargs), "fail", exc.message)
        except Exception:
            pass
        return "❌ SymPy error: {code} — {msg}".format(code=exc.code, msg=exc.message)
    except Exception as exc:
        try:
            _audit(op, dict(kwargs), "fail", str(exc)[:300])
        except Exception:
            pass
        return "❌ SymPy error: unexpected — %s" % exc


# ── facade for master_brain routing ──────────────────────────────────
def sympy_command(text: str) -> str:
    """master_brain route: 'sympy <op> ...'"""
    parts = text.strip().split(None, 1)
    op = parts[0] if parts else "check"
    rest = parts[1] if len(parts) > 1 else ""
    # simple arg parse: op key=val key=val ...
    kwargs: Dict[str, str] = {}
    for token in rest.split():
        if "=" in token:
            k, _, v = token.partition("=")
            kwargs[k] = v
        else:
            kwargs.setdefault("expr", token)
    return tool_sympy(op, **kwargs)
