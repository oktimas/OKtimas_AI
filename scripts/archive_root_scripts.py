"""Root ke one-off scripts ko safe tareeqe se archive karo (dry-run default).

Root me ~500 `fix_*.py`, `check_*.py`, `integrate_*.py` jaisi files pari hain jo
project ka hissa nahi — sirf shor hain. Ye script:

  1. Root ki .py files me se one-off patterns match karta hai
  2. Har candidate ke liye poore repo me reference dhoondta hai (kisi aur file
     me import/naam mention ho to SKIP)
  3. Protected allowlist (main.py, config.py, conftest.py...) kabhi touch nahi
  4. Manifest likhta hai (kya move hoga, kyun, kya skip)

Usage:
    python scripts/archive_root_scripts.py                 # manifest (dry-run)
    python scripts/archive_root_scripts.py --apply         # actually move
    python scripts/archive_root_scripts.py --apply --to _archive/root_scripts
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

PATTERNS = [
    r"^fix_.*\.py$", r"^check_.*\.py$", r"^verify_.*\.py$", r"^integrate_.*\.py$",
    r"^.*_integration\.py$",
    r"^add_.*\.py$", r"^update_.*\.py$", r"^register_.*\.py$", r"^run_all_.*\.py$",
    r"^run_remaining.*\.py$", r"^run_.*test.*\.py$",
    r"^diag.*\.py$", r"^final_.*\.py$", r"^mark_all_done\.py$", r"^restore_registry\.py$",
    r"^rewrite_.*\.py$", r"^_probe_.*\.py$", r"^_read_.*\.py$", r"^_test\.py$",
    r"^_check_.*\.py$", r"^_run_.*\.py$", r"^_verify_.*\.py$", r"^check_state\.py$",
    r"^explore\.py$", r"^get_mem\.py$", r"^read_.*\.py$", r"^test_.*\.py$",
    r"^manual_.*\.py$", r"^phase_.*\.py$", r"^task\d+_.*\.py$", r"^copy_repos.*\.ps1$",
    r"^move_repos.*\.ps1$", r"^feature_source_cloner\.ps1$", r"^hydrate_.*\.ps1$",
    r"^fix_reg\.bat$",
]
PROTECTED = {
    "main.py", "config.py", "conftest.py", "setup.py", "knowledge_graph.py",
    "dashboard_run.pyw", "always_on.pyw", "OKTIMAS_Desktop.pyw", "run_tests.py",
    "run_tests_once.py", "run_bench.py", "run_bench2.py",
}
# in files me reference check skip karne ki zaroorat nahi (khud hi one-off hain)
SKIP_SCAN_DIRS = {"node_modules", "frontend", ".git", "__pycache__", "_archive",
                  ".tmp_test", "browser_profile", "vendor", "_vendor", ".venv",
                  "repos", "github_research", "external", "imported_from_desktop",
                  "anthropics_skills_clone", "claude-skills-collection", "dist",
                  "output", "generated_images", "models", "files", "data", "db",
                  "screenshots", "logs", "projects", "memory", "secrets",
                  "benchmarks", "installer", ".pytest_cache", ".deeplval"}
SCAN_ROOTS = ("brain", "tools", "tests", "scripts", "api", "lib", "security",
              "monitoring", "communication", "installer", "benchmarks")


def candidates() -> list[str]:
    pats = [re.compile(p) for p in PATTERNS]
    out = []
    for name in sorted(os.listdir(".")):
        if not os.path.isfile(name):
            continue
        if name in PROTECTED:
            continue
        if any(p.match(name) for p in pats):
            out.append(name)
    return out


def _scan_texts() -> dict[str, list[str]]:
    """Core dirs + root files me candidate naam dhoondo (bounded scan)."""
    names = set(candidates())
    refs: dict[str, list[str]] = {n: [] for n in names}
    # `brain.agno_integration` ya `tools\\x_integration` ko root file ka reference
    # na samjho — sirf bare module name chahiye (lookbehind: dot/slash nahi).
    stems = {n: os.path.splitext(n)[0] for n in names}
    stem_re = {n: re.compile(r"(?<![.\w/\\])" + re.escape(stems[n]) + r"\b") for n in names}
    pkg_ref = re.compile(r"(?:from\s+(?:brain|tools)\s+import\s+|\b(?:brain|tools)[./\\])$")
    exts = (".py", ".pyw", ".json", ".ps1", ".bat", ".toml", ".yml", ".yaml")
    SELF = os.path.abspath("scripts/archive_root_scripts.py")

    def scan_file(path: str) -> None:
        if not path.endswith(exts):
            return
        if os.path.basename(path) in names:
            return
        if os.path.abspath(path) == SELF:
            return
        # apna hi manifest/report references create kar deta hai — skip
        if "root_scripts_manifest" in path or "AUDIT_2026-11-28" in path:
            return
        try:
            with open(path, encoding="utf-8", errors="ignore") as fh:
                text = fh.read(200_000)
        except OSError:
            return
        low = text.lower()
        for name, rx in stem_re.items():
            # sasta substring prefilter pehle, phir precise match
            if stems[name].lower() not in low:
                continue
            for m in rx.finditer(text):
                ctx = text[max(0, m.start() - 40):m.start()]
                if not pkg_ref.search(ctx):
                    refs[name].append(path)
                    break

    for root in SCAN_ROOTS:
        if not os.path.isdir(root):
            continue
        for dirpath, dirs, files in os.walk(root):
            dirs[:] = [d for d in dirs if d not in SKIP_SCAN_DIRS and not d.startswith(".")]
            for f in files:
                scan_file(os.path.join(dirpath, f))
    for f in os.listdir("."):
        if os.path.isfile(f):
            scan_file(f)
    return refs


def main(argv: list[str]) -> int:
    apply = "--apply" in argv
    dest = "_archive/root_scripts_2026-11-28"
    if "--to" in argv:
        dest = argv[argv.index("--to") + 1]

    cand = candidates()
    refs = _scan_texts()
    move, keep = [], []
    for name in cand:
        if refs.get(name):
            keep.append({"file": name, "reason": "referenced", "by": refs[name][:5]})
        else:
            move.append(name)

    manifest = {
        "generated": "2026-11-28",
        "root_py_total": sum(1 for n in os.listdir(".") if n.endswith((".py", ".pyw"))),
        "candidates": len(cand),
        "to_move": move,
        "skipped": keep,
        "destination": dest,
    }
    out = os.path.join(BASE, "docs", "root_scripts_manifest.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=1, ensure_ascii=False)

    print(f"root candidates: {len(cand)} | to move: {len(move)} | kept (referenced): {len(keep)}")
    print(f"manifest: docs/root_scripts_manifest.json")
    if keep:
        print("kept examples:", ", ".join(k["file"] for k in keep[:8]))
    if not apply:
        print("DRY-RUN — kuch move nahi hua. Apply: --apply")
        return 0

    os.makedirs(dest, exist_ok=True)
    moved = 0
    for name in move:
        target = os.path.join(dest, name)
        try:
            r = subprocess.run(["git", "ls-files", "--error-unmatch", name],
                               capture_output=True, text=True)
            if r.returncode == 0:
                subprocess.run(["git", "mv", name, target], check=True)
            else:
                os.replace(name, target)
            moved += 1
        except Exception as exc:  # noqa: BLE001
            print(f"  ! {name}: {exc}")
    print(f"moved {moved} file(s) -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
