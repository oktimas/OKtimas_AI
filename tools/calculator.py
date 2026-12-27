"""
OKTIMAS CALCULATOR ENGINE v1.0 — EXACT MATH, ZERO RISK
======================================================================
Blueprint line 31: "Calculator for exact arithmetic" — plus unit/date
conversion (blueprint capability D). SAFETY: ast-based whitelist eval —
koi eval()/exec() NAHI, koi name lookup NAHI, koi attribute NAHI.
Injection ("__import__('os')") syntax error ban jata hai.
Router: calc <expression> | convert 5 km to miles | date diff ... | ...
"""
import ast
import operator
import datetime

_ALLOWED_BINOPS = {
    ast.Add: operator.add, ast.Sub: operator.sub,
    ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}

# Unit conversion (same family me ratio-based)
_UNITS = {
    "length": {"mm": 0.001, "cm": 0.01, "m": 1.0, "km": 1000.0,
               "inch": 0.0254, "in": 0.0254, "feet": 0.3048, "ft": 0.3048,
               "yard": 0.9144, "mile": 1609.344, "miles": 1609.344},
    "weight": {"mg": 1e-6, "g": 0.001, "kg": 1.0, "ton": 1000.0,
               "ounce": 0.0283495, "oz": 0.0283495,
               "pound": 0.453592, "lb": 0.453592, "lbs": 0.453592},
    "data": {"byte": 1, "b": 1, "kb": 1024, "mb": 1024**2,
             "gb": 1024**3, "tb": 1024**4},
    "time": {"second": 1, "seconds": 1, "sec": 1, "s": 1,
             "minute": 60, "minutes": 60, "min": 60,
             "hour": 3600, "hours": 3600, "h": 3600,
             "day": 86400, "days": 86400, "week": 604800, "weeks": 604800},
}


def _safe_eval_node(node):
    if isinstance(node, ast.Expression):
        return _safe_eval_node(node.body)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"constant type {type(node.value).__name__} not allowed")
    if isinstance(node, ast.BinOp):
        op = _ALLOWED_BINOPS.get(type(node.op))
        if op is None:
            raise ValueError("operator not allowed")
        left = _safe_eval_node(node.left)
        right = _safe_eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 100:
            raise ValueError("exponent bohat bara (DoS guard)")
        return op(left, right)
    if isinstance(node, ast.UnaryOp):
        op = _ALLOWED_UNARY.get(type(node.op))
        if op is None:
            raise ValueError("unary operator not allowed")
        return op(_safe_eval_node(node.operand))
    raise ValueError(f"syntax {type(node).__name__} not allowed — sirf + - * / // % ** ( ) numbers")


def safe_calc(expr):
    """Whitelist-AST exact arithmetic. Raises ValueError on invalid/unsafe."""
    if not expr or len(expr) > 300:
        raise ValueError("expression khali ya bohat lamba")
    # Roman Urdu pre-process: 'x'/'X' as multiply? risky — sirf '*' allow.
    expr = expr.replace("^", "**").replace(",", "")
    tree = ast.parse(expr, mode="eval")
    return _safe_eval_node(tree)


def _format_num(v):
    if isinstance(v, float) and v.is_integer() and abs(v) < 1e15:
        return f"{int(v):,}"
    if isinstance(v, float):
        s = f"{v:,.6f}".rstrip("0").rstrip(".")
        return s
    return f"{v:,}"


def _convert(q):
    """convert 5 km to miles | 72 f to c"""
    t = q.lower().replace("to", " ").split()
    nums = [w for w in t if w.replace(".", "").replace("-", "").isdigit()]
    words = [w for w in t if not w.replace(".", "").replace("-", "").isdigit()]
    if len(nums) < 1 or len(words) < 1:
        return "❌ Format: 'convert 5 km to miles' ya 'convert 72 f to c'"
    val = float(nums[0])
    if len(words) == 2 and words[0] in ("f", "fahrenheit", "c", "celsius"):
        src, dst = words[0], words[1]
        if src.startswith("f") and dst.startswith("c"):
            return f"🌡️ {val}°F = {((val - 32) * 5 / 9):.1f}°C"
        if src.startswith("c") and dst.startswith("f"):
            return f"🌡️ {val}°C = {((val * 9 / 5) + 32):.1f}°F"
        if src.startswith("c") and dst.startswith("k"):
            return f"🌡️ {val}°C = {(val + 273.15):.2f} K"
        if src.startswith("k") and dst.startswith("c"):
            return f"🌡️ {val} K = {(val - 273.15):.2f}°C"
    if len(words) >= 2:
        src, dst = words[0], words[-1]
        for family, table in _UNITS.items():
            if src in table and dst in table:
                out = val * table[src] / table[dst]
                return (f"📐 {val:,.4g} {src} = {_format_num(out)} {dst}\n"
                        f"   (family: {family})")
        return f"❌ '{src}' → '{dst}' conversion nahi mila. Families: length, weight, data, time, temp (f/c/k)"
    return "❌ Format: 'convert <value> <unit> to <unit>'"


def _date_cmd(q):
    """date diff 2026-10-09 2026-12-25 | date add 2026-10-09 45 days | date today"""
    t = q.lower().split()
    today = datetime.date.today()
    if not t or t[0] == "today":
        return (f"📅 Aaj: {today.strftime('%A, %d %B %Y')}\n"
                f"   ISO: {today.isoformat()} | Week {today.isocalendar()[1]}/52 | "
                f"Saal ka din {today.timetuple().tm_yday}/365")
    if t[0] == "diff" and len(t) >= 3:
        try:
            d1 = datetime.date.fromisoformat(t[1])
            d2 = datetime.date.fromisoformat(t[2])
        except ValueError:
            return "❌ Date format YYYY-MM-DD hona chahiye"
        delta = (d2 - d1).days
        direction = "aage" if delta >= 0 else "peechay"
        return (f"📅 {d1} se {d2}: {abs(delta)} din {direction}\n"
                f"   = {abs(delta)/7:.1f} hafte | {abs(delta)/30.44:.1f} mahine (approx)")
    if t[0] == "add" and len(t) >= 3:
        try:
            d1 = datetime.date.fromisoformat(t[1])
            n = int(t[2])
        except ValueError:
            return "❌ Format: 'date add 2026-10-09 45'"
        return f"📅 {d1} + {n} din = {(d1 + datetime.timedelta(days=n)).strftime('%A, %d %B %Y')}"
    return "❌ Format: 'date today' | 'date diff 2026-10-09 2026-12-25' | 'date add 2026-10-09 45'"


def calculator_command(text=""):
    t = (text or "").strip()
    low = t.lower()
    if low.startswith("convert"):
        return _convert(t[len("convert"):].strip())
    if low.startswith("date"):
        return _date_cmd(t[len("date"):].strip())
    if low.startswith("calc "):
        t = t[len("calc "):].strip()
        low = t.lower()
    if not t:
        return ("🧮 CALCULATOR — exact math (ast-safe, koi injection nahi)\n"
                "─" * 46 +
                "\n  calc 1250*18+450\n"
                "  calc 2**10 | (45000/12)*5\n"
                "  convert 5 km to miles | 72 f to c | 2 gb to mb\n"
                "  date today | date diff 2026-10-09 2026-12-25\n"
                "  date add 2026-10-09 45   (45 din aage kya date hai)\n"
                "  Operators: + - * / // % ** ( )")
    # "X% of Y" preprocessing
    if "% of " in low:
        try:
            pct, rest = low.split("% of", 1)
            return f"🧮 {t} = {_format_num(float(pct.strip()) / 100 * safe_calc(rest.strip()))}"
        except (ValueError, ZeroDivisionError):
            pass
    try:
        result = safe_calc(t)
        return f"🧮 {t} = {_format_num(result)}"
    except ZeroDivisionError:
        return "❌ Zero par divide nahi ho sakta"
    except (ValueError, SyntaxError) as e:
        return f"❌ {e}\n💡 Example: calc (45000/12)*5 — sirf numbers aur + - * / // % ** ( )"
