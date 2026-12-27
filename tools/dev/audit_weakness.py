import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""OKTIMAS deep weakness audit — static analysis of the whole codebase."""
import ast, os, json

results = {
    "bare_except": [], "except_pass": [], "eval_exec": [],
    "shell_true": [], "hardcoded_secret": [], "no_timeout_requests": [],
    "syntax_errors": [],
}
SECRET_PAT = re_pat = None
import re
SECRET_RE = re.compile(r"(api[_-]?key|password|secret|token)\s*=\s*['\"]([A-Za-z0-9_\-]{16,})['\"]", re.I)

for root, dirs, fs in os.walk("."):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git", "browser_profile", "models", "screenshots", "logs", "output", "projects", "data", "memory-bank", "monitoring", ".qodo", ".vscode")]
    for f in fs:
        if not f.endswith(".py"):
            continue
        p = os.path.abspath(os.path.join(root, f))
        try:
            src = open(p, encoding="utf-8", errors="ignore").read()
            tree = ast.parse(src)
        except SyntaxError as e:
            results["syntax_errors"].append(f"{p}: {e}")
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler) and node.type is None:
                results["bare_except"].append(f"{p}:{node.lineno}")
            elif isinstance(node, ast.ExceptHandler):
                if all(isinstance(s, ast.Pass) for s in node.body) and len(node.body) == 1:
                    results["except_pass"].append(f"{p}:{node.lineno}")
            if isinstance(node, ast.Call):
                fn = node.func
                fname = getattr(fn, "id", "") or getattr(fn, "attr", "")
                if fname in ("eval", "exec"):
                    results["eval_exec"].append(f"{p}:{node.lineno}:{fname}")
                if fname == "Popen" and any(
                    getattr(k, "arg", "") == "shell" for k in node.keywords):
                    results["shell_true"].append(f"{p}:{node.lineno}")
            if isinstance(node, ast.Call) and getattr(getattr(node, "func", None), "attr", "") == "get":
                # requests.get without timeout
                if isinstance(node.func.value, ast.Name) and node.func.value.id == "requests":
                    if not any(getattr(k, "arg", "") == "timeout" for k in node.keywords):
                        results["no_timeout_requests"].append(f"{p}:{node.lineno}")
        for i, line in enumerate(src.splitlines(), 1):
            if SECRET_RE.search(line) and "os.getenv" not in line and "test" not in p.lower():
                results["hardcoded_secret"].append(f"{p}:{i}")

print(json.dumps({k: len(v) for k, v in results.items()}, indent=1))
print("\n--- SAMPLES ---")
for k, v in results.items():
    for item in v[:6]:
        print(f"[{k}] {item}")
