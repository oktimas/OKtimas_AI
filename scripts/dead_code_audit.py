"""DEAD CODE AUDIT — konsa module kisi kaam ka nahi (kisi registry/entry se reachable nahi)?

Kya karta hai:
  1. brain/ + tools/ ke har .py ka module name + imports (AST + dynamic string refs)
  2. Roots: brain/tool_registry.py, main.py, dashboard, always_on, web_dashboard, api/
  3. BFS se "production reachable" set
  4. Tests ko alag roots maan kar "test-only reachable" set
  5. Baqi = UNREACHABLE (candidates for archive)

Usage:
    python scripts/dead_code_audit.py
    python scripts/dead_code_audit.py --md docs/DEAD_CODE.md --json out.json
"""
from __future__ import annotations

import ast
import json
import os
import re
import subprocess
import sys
from collections import defaultdict, deque

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

ROOTS_PROD = [
    "brain.tool_registry",
    "brain.web_dashboard",
    "brain.safe_import",
    "brain.doctor",
    "brain.desktop_shell",
    "brain.master_brain",
    "brain.agent_os",
    "brain.health",
    "brain.__main__",
    "tools.__main__",
]
EXTRA_ROOT_FILES = ["main.py", "dashboard_run.pyw", "always_on.pyw", "OKTIMAS_Desktop.pyw"]
DYN_RE = re.compile(r"""["']((?:brain|tools)\.[A-Za-z_][\w.]*)["']""")


def module_name(path: str) -> str:
    rel = os.path.relpath(path, BASE).replace("\\", "/")
    mod = rel[:-3].replace("/", ".")
    if mod.endswith(".__init__"):
        mod = mod[: -len(".__init__")]
    return mod


def files_to_module(path: str) -> str | None:
    return module_name(path)


def collect_files(*dirs: str) -> list[str]:
    out = []
    for d in dirs:
        for dirpath, subdirs, names in os.walk(d):
            subdirs[:] = [s for s in subdirs if s not in ("__pycache__", ".git")]
            for n in names:
                if n.endswith(".py"):
                    out.append(os.path.join(dirpath, n))
    return out


def imports_of(path: str) -> set[str]:
    try:
        with open(path, encoding="utf-8", errors="ignore") as fh:
            src = fh.read()
    except OSError:
        return set()
    found: set[str] = set()
    try:
        tree = ast.parse(src)
    except SyntaxError:
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom):
                if not node.module:
                    continue
                base = node.module
                if node.level:  # relative import
                    pkg = module_name(path).split(".")
                    if not path.endswith("__init__.py"):
                        pkg = pkg[:-1]
                    base = ".".join(pkg[: len(pkg) - node.level + 1] + ([base] if base else []))
                found.add(base)
                for alias in node.names:
                    found.add(f"{base}.{alias.name}")
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    found.add(alias.name)
    for m in DYN_RE.finditer(src):
        found.add(m.group(1))
    # Wave registries load bridges dynamically via string concat; surface them.
    # Match every wave (b, c, d, e, f, g, ...) so a new wave can never be
    # mis-read as dead code and quarantined by mistake.
    if os.path.basename(path).startswith("wave_repos"):
        for m in re.finditer(r"'([a-z0-9_]+)':\s*\{'num':", src):
            found.add("brain.%s_integration" % m.group(1))
    return found


def main(argv: list[str]) -> int:
    files = collect_files("brain", "tools")
    by_module = {files_to_module(f): f for f in files}
    edges: dict[str, set[str]] = defaultdict(set)
    for mod, path in by_module.items():
        for imp in imports_of(path):
            # exact match ya parent package match
            parts = imp.split(".")
            for i in range(len(parts), 0, -1):
                candidate = ".".join(parts[:i])
                if candidate in by_module:
                    edges[mod].add(candidate)
                    break

    def bfs(roots: list[str]) -> set[str]:
        seen: set[str] = set()
        q = deque(r for r in roots if r in by_module)
        while q:
            cur = q.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            for nxt in edges.get(cur, ()):  # noqa: PLC0206
                if nxt not in seen:
                    q.append(nxt)
        return seen

    prod = bfs(ROOTS_PROD)
    test_files = collect_files("tests")
    test_roots = []
    for t in test_files:
        for imp in imports_of(t):
            parts = imp.split(".")
            for i in range(len(parts), 0, -1):
                cand = ".".join(parts[:i])
                if cand in by_module:
                    test_roots.append(cand)
                    break
    via_tests = bfs(test_roots) - prod
    unreachable = set(by_module) - prod - via_tests

    # entry files se bhi reachability (path-based)
    entry_mods = set()
    for f in EXTRA_ROOT_FILES:
        if os.path.isfile(f):
            for imp in imports_of(f):
                parts = imp.split(".")
                for i in range(len(parts), 0, -1):
                    cand = ".".join(parts[:i])
                    if cand in by_module:
                        entry_mods.add(cand)
                        break
    prod_with_entries = prod | bfs(list(entry_mods))
    unreachable = set(by_module) - prod_with_entries - via_tests

    # Quarantine candidates: top-level (brain/x.py, tools/y.py), generated suffix,
    # koi __main__ block nahi (yani manual CLI utility nahi), aur unreachable.
    #
    # IMPORTANT (2026-12-05): `*_integration/_layer/_tool` bridges are NOT safely
    # quarantinable by static analysis alone. `brain/safe_import.py::guess_module_for_name`
    # maps any tool name to `brain.<stem>_integration|_layer|_tool` at runtime, and
    # `brain/tool_registry.py` lazy-binds dozens of them. Static BFS calls them
    # "unreachable" even though the registry reaches them dynamically. So we split:
    #   - dynamic bridges   : top-level generated suffix modules -> flagged but NOT
    #                         a quarantine candidate (reachable by naming convention).
    #   - real candidates   : unreachable, generated-suffix, no __main__, tracked in
    #                         git, unchanged in the worktree, NOT referenced by any
    #                         other tracked file (docs/DEAD_CODE.md is our own output
    #                         and is excluded from the reference scan).
    GEN_SUFFIX = ("_integration", "_layer", "_tool")
    _TRACKED = None

    def _tracked() -> frozenset:
        nonlocal _TRACKED
        if _TRACKED is None:
            try:
                out = subprocess.check_output(["git", "ls-files"], text=True)
                _TRACKED = frozenset(p.strip().replace("\\", "/") for p in out.splitlines() if p.strip())
            except Exception:
                _TRACKED = frozenset()
        return _TRACKED

    def _git_status() -> frozenset:
        """Working-tree touched paths (modified/untracked) — never quarantine those."""
        try:
            out = subprocess.check_output(["git", "status", "--porcelain"], text=True)
        except Exception:
            return frozenset()
        touched = set()
        for line in out.splitlines():
            if not line:
                continue
            p = line[3:].strip()
            if p:
                touched.add(p.replace("\\", "/"))
        return frozenset(touched)

    dynamic_bridges = []
    quarantine = []
    touched = _git_status()
    tracked = _tracked()

    # Single-pass reference scan: ek git grep me saare candidate module names.
    # (Har candidate ke liye alag git grep = 600+ process spawns; ek hi pass karo.)
    candidate_specs = []  # (mod, stem, path) only for generated-suffix unreachable
    for mod in sorted(unreachable):
        parts = mod.split(".")
        if len(parts) != 2 or parts[0] not in ("brain", "tools"):
            continue
        stem = parts[1]
        if not stem.endswith(GEN_SUFFIX):
            continue
        path = by_module[mod]
        try:
            src = open(path, encoding="utf-8", errors="ignore").read()
        except OSError:
            continue
        if "__main__" in src:
            continue
        candidate_specs.append((mod, stem, path))
        dynamic_bridges.append(mod)

    _REF_SET = None

    def _referenced_anywhere() -> set:
        """Literal qualified names. NOTE: empire_* are built by string-concat
        (`empire_repos.py::module_of` -> 'brain.empire_' + slug + '_integration'),
        so their literal name never appears — they are ALWAYS reached dynamically.
        We therefore include them as referenced by convention, never as candidates."""
        nonlocal _REF_SET
        if _REF_SET is not None:
            return _REF_SET
        out = set()
        alt_parts = [re.escape(m) for m, _s, _p in candidate_specs
                     if not m.split(".")[-1].startswith("empire_")]
        if not alt_parts:
            # sab empire_* hain -> wo convention se referenced hain
            _REF_SET = out
            return out
        alt = "|".join(alt_parts)
        try:
            r = subprocess.run(
                ["git", "grep", "-l", "-E", alt, "--", "."],
                capture_output=True, text=True,
            )
        except Exception:
            _REF_SET = out
            return out
        if r.returncode not in (0, 1):  # 1 = koi match nahi (git grep semantics)
            _REF_SET = out
            return out
        files = set()
        for line in (r.stdout or "").splitlines():
            h = line.strip().replace("\\", "/")
            if h and not h.startswith("docs/DEAD_CODE.md"):
                files.add(h)
        # Inh files me se kaunsa qualified name match karta hai?
        for mod, _s, _p in candidate_specs:
            if mod.split(".")[-1].startswith("empire_"):
                continue  # dynamic-concat, skip
            rel = _p.replace("\\", "/")
            for f in files:
                if f == rel:
                    continue  # khud hi apni file
                try:
                    src = open(f, encoding="utf-8", errors="ignore").read()
                except OSError:
                    continue
                if mod in src:
                    out.add(mod)
                    break
        _REF_SET = out
        return out

    import time as _time
    _now = _time.time()
    referenced_anywhere = _referenced_anywhere()
    # Reference-scan false-negative caveat: `brain/*_integration` bridging modules are
    # reachable at RUNTIME through safe_import naming convention (guess_module_for_name),
    # even without any literal import. A candidate is only reported when it is tracked,
    # untouched in the worktree, not literally imported anywhere, NOT an empire_* bridge,
    # AND older than 48h (no session is actively writing it). With all conditions, the
    # set below should be near-empty -> that IS the honest result: nothing safe to archive
    # while the concurrent wave session is regenerating bridges.
    for mod, _s, path in candidate_specs:
        rel = path.replace("\\", "/")
        stem = mod.split(".")[-1]
        if stem.startswith("empire_"):
            continue  # dynamic concat -> live
        age_h = (_now - os.path.getmtime(path)) / 3600
        if rel not in tracked or rel in touched or age_h <= 48:
            continue
        if mod in referenced_anywhere:
            continue
        quarantine.append(mod)

    report = {
        "modules_total": len(by_module),
        "production_reachable": len(prod | bfs(list(entry_mods))),
        "test_only_reachable": len(via_tests),
        "unreachable": len(unreachable),
        "quarantine_candidates": len(quarantine),
        "dynamic_bridges": len(dynamic_bridges),
        "unreachable_modules": sorted(unreachable),
        "quarantine_modules": quarantine,
        "dynamic_bridge_modules": sorted(dynamic_bridges),
        "test_only_modules": sorted(via_tests),
        "edges": sum(len(v) for v in edges.values()),
    }

    print(f"modules (brain+tools) : {report['modules_total']}")
    print(f"production reachable  : {report['production_reachable']}")
    print(f"test-only reachable   : {report['test_only_reachable']}")
    print(f"UNREACHABLE           : {report['unreachable']}")
    print(f"dynamic bridges       : {report['dynamic_bridges']} "
          f"(safe_import naming convention = LIVE, never quarantine)")
    print(f"quarantine candidates : {report['quarantine_candidates']} "
          f"(tracked + unchanged + unreferenced)")
    print("\nunreachable sample:")
    for m in sorted(unreachable)[:25]:
        print("  ", m)

    if "--json" in argv:
        out = argv[argv.index("--json") + 1]
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=1, ensure_ascii=False)
    if "--md" in argv:
        out = argv[argv.index("--md") + 1]
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("# OKTIMAS DEAD CODE AUDIT\n\n")
            fh.write(f"| metric | value |\n|---|---|\n")
            fh.write(f"| modules (brain+tools) | {report['modules_total']} |\n")
            fh.write(f"| production reachable | {report['production_reachable']} |\n")
            fh.write(f"| test-only reachable | {report['test_only_reachable']} |\n")
            fh.write(f"| unreachable | {report['unreachable']} |\n")
            fh.write(f"| dynamic bridges | {report['dynamic_bridges']} |\n")
            fh.write(f"| safe quarantine candidates | {report['quarantine_candidates']} |\n\n")
            fh.write("## Safety (2026-12-05)\n\n"
                      "---\n"
                      "1. **Dynamic bridges are LIVE.** `brain/safe_import.py::guess_module_for_name` maps any tool name\n"
                      "   to `brain.<stem>_integration|_layer|_tool` at runtime and `brain/tool_registry.py` lazy-binds\n"
                      "   dozens of them. Static BFS calling them \"unreachable\" is expected — they are reached by a\n"
                      "   naming convention. **They must never be quarantined.**\n"
                      "2. A module is a **safe quarantine candidate** only when ALL hold: tracked in git, unchanged in\n"
                      "   the working tree, and not referenced by any other tracked file (`docs/DEAD_CODE.md` is this\n"
                      "   audit's own output and is ignored as a reference).\n"
                      "3. Untracked / modified files (fresh work from any session) are never candidates.\n"
                      "---\n\n")
            fh.write("## Safe quarantine candidates\n\n")
            for m in report["quarantine_modules"][:200]:
                fh.write(f"- `{m}`\n")
            fh.write("\n## Dynamic bridges (LIVE — do not quarantine, sample)\n\n")
            for m in report["dynamic_bridge_modules"][:60]:
                fh.write(f"- `{m}`\n")
            fh.write("\n## Unreachable modules (poori list)\n\n")
            for m in sorted(unreachable):
                fh.write(f"- `{m}`\n")
        print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
