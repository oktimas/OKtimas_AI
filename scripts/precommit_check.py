"""Pre-commit gate — galti commit hone se pehle pakdo.

Checks (sirf staged files par, is liye fast):
  1. Har staged .py compile hota hai? (syntax)
  2. Secret leak: .env / API keys / tokens staged hain?
  3. Bada file (>2MB) staged? (accidental binary/DB)
  4. Optional-import guards: koi `except ImportError` (pure import try) bacha?
  5. `TOOLS` registry wali files me syntax-level sanity (TODOs nahi rokte)

Usage:
    python scripts/precommit_check.py --staged
    python scripts/precommit_check.py --all      # poora brain/tools compile

Exit 1 = commit block.
"""
from __future__ import annotations

import ast
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

SECRET_PATTERNS = [
    re.compile(r"(?<![A-Za-z0-9])sk-[A-Za-z0-9_\-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{30,}"),
    re.compile(r"AIza[0-9A-Za-z_\-]{30,}"),
    re.compile(r"-----BEGIN (?:RSA |EC )?PRIVATE KEY-----"),
    re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"),
]
# dummy/sample tokens jo docs/tests me aate hain
DUMMY_MARKERS = ("abcdef", "1234567890", "example", "dummy", "xxxx", "your-key", "placeholder")
SKIP_SYNTAX_PARTS = ("/fixtures/", "\\fixtures\\", "unparseable")
ALLOWED_SECRET_FILES = {".env.example"}
MAX_BYTES = 2 * 1024 * 1024


def staged_files() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "diff", "--cached", "--name-only", "--diff-filter=ACM"],
            capture_output=True, text=True, check=True).stdout
    except Exception:
        return []
    return [line.strip() for line in out.splitlines() if line.strip()]


def all_py() -> list[str]:
    files = []
    for root in ("brain", "tools", "lib", "api", "security", "monitoring", "tests", "roadmap"):
        if not os.path.isdir(root):
            continue
        for dirpath, dirs, names in os.walk(root):
            dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
            files.extend(os.path.join(dirpath, n) for n in names if n.endswith(".py"))
    return files


def check_syntax(files: list[str]) -> list[str]:
    errors = []
    for f in files:
        norm = f.replace("\\", "/")
        if any(part.strip("/") in norm for part in SKIP_SYNTAX_PARTS):
            continue  # jaan bujh kar unparseable fixtures
        try:
            with open(f, "rb") as fh:
                compile(fh.read(), f, "exec")
        except SyntaxError as exc:
            errors.append(f"{f}:{exc.lineno}: {exc.msg}")
        except OSError:
            pass  # OneDrive cloud-only file — doctor pakadta hai
    return errors


def check_secrets(files: list[str]) -> list[str]:
    hits = []
    for f in files:
        base = os.path.basename(f)
        norm = f.replace("\\", "/")
        if base in ALLOWED_SECRET_FILES:
            continue
        if base == ".env":
            hits.append(f"{f}: .env kabhi commit na karo (gitignore me hai)")
            continue
        # test fixtures / docs me dummy keys expected hain
        if norm.startswith(("tests/", "docs/", "_archive/")):
            continue
        try:
            with open(f, encoding="utf-8", errors="ignore") as fh:
                text = fh.read(200_000)
        except OSError:
            continue
        for pat in SECRET_PATTERNS:
            m = pat.search(text)
            if m:
                token = m.group(0)
                if any(marker in token.lower() for marker in DUMMY_MARKERS):
                    break  # sample/dummy token
                hits.append(f"{f}: secret jaisa pattern ({token[:4]}…{len(token)} chars)")
                break
    return hits


def check_sizes(files: list[str]) -> list[str]:
    hits = []
    for f in files:
        try:
            size = os.path.getsize(f)
        except OSError:
            continue
        if size > MAX_BYTES:
            hits.append(f"{f}: {size/1024/1024:.1f}MB (>2MB)")
    return hits


def _pure_import_body(nodes: list[ast.stmt]) -> bool:
    if not nodes:
        return False
    for n in nodes:
        if isinstance(n, (ast.Import, ast.ImportFrom, ast.Pass)):
            continue
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant):
            continue
        if isinstance(n, ast.Assign):
            if all(isinstance(t, ast.Name) for t in n.targets) and isinstance(n.value, (ast.Constant, ast.Name)):
                continue
        return False
    return True


def check_guards(files: list[str]) -> list[str]:
    hits = []
    for f in files:
        if not f.endswith(".py"):
            continue
        norm = f.replace("\\", "/")
        # Tests me ImportError ko fail-loud rehna chahiye; skills/* vendored scripts hain.
        if norm.startswith("tests/") or norm.startswith("brain/skills/"):
            continue
        try:
            with open(f, encoding="utf-8") as fh:
                tree = ast.parse(fh.read())
        except (OSError, SyntaxError, UnicodeDecodeError):
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Try) or not _pure_import_body(node.body):
                continue
            for h in node.handlers:
                if not (isinstance(h.type, ast.Name) and h.type.id == "ImportError"):
                    continue
                # deliberate re-raise (domain error) — theek hai
                if any(isinstance(x, ast.Raise) for x in ast.walk(h)):
                    continue
                hits.append(f"{f}:{h.lineno}: optional import sirf ImportError pakad raha hai")
    return hits


def main(argv: list[str]) -> int:
    files = all_py() if "--all" in argv else staged_files()
    if not files and "--staged" in argv:
        print("precommit: koi staged file nahi")
        return 0
    py = [f for f in files if f.endswith(".py")]

    problems: list[tuple[str, list[str]]] = [
        ("syntax", check_syntax(py)),
        ("secrets", check_secrets(files)),
        ("sizes", check_sizes(files)),
        ("import-guards", check_guards(py)),
    ]
    bad = [(name, items) for name, items in problems if items]
    print(f"precommit: {len(files)} file(s) checked ({len(py)} python)")
    for name, items in bad:
        print(f"  ✗ {name}: {len(items)}")
        for item in items[:10]:
            print(f"      {item}")
    if bad:
        print("COMMIT BLOCKED — upar wale fix karo (ya `git commit --no-verify` sirf jaan bujh kar).")
        return 1
    print("precommit: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
