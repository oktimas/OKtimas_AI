#!/usr/bin/env python
"""Measure what OKTIMAS can actually DO with each repo911 repo right now.

Claiming "911 repos integrated" is cheap; this tool makes it falsifiable.
For every repo it records a capability level backed by evidence:

    runnable      a local package imports or a CLI binary is on PATH
    index         the clone has a parseable curated README (offline knowledge)
    source-only   clone exists, code present, but nothing importable/runnable here
    metadata-only no clone — record/licence/index facts only

Output: docs/repo911/CAPABILITIES.json (+ printed summary)

Usage: python scripts/repo911_capabilities.py [--probe-imports]
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT = ROOT / "docs" / "repo911" / "CAPABILITIES.json"
INDEX = ROOT / "docs" / "repo911" / "INDEX.json"


def _read(path: Path, cap: int = 120_000) -> str:
    try:
        with path.open("rb") as fh:
            return fh.read(cap).decode("utf-8", errors="replace")
    except OSError:
        return ""


def python_entry_points(cdir: Path) -> list[str]:
    names: list[str] = []
    for fname in ("pyproject.toml", "setup.py", "setup.cfg"):
        p = cdir / fname
        if not p.is_file():
            continue
        text = _read(p)
        names += re.findall(r"(?m)^\s*([A-Za-z0-9_.-]+)\s*=\s*[\"'][A-Za-z0-9_.]+:[A-Za-z0-9_]", text)
        m = re.search(r"console_scripts\s*=\s*\[(.*?)\]", text, re.S)
        if m:
            names += re.findall(r"([A-Za-z0-9_.-]+)\s*=", m.group(1))
    return sorted(set(names))[:12]


def npm_bins(cdir: Path) -> list[str]:
    p = cdir / "package.json"
    if not p.is_file():
        return []
    try:
        data = json.loads(_read(p))
    except Exception:  # noqa: BLE001
        return []
    bins = data.get("bin")
    if isinstance(bins, str):
        return [Path(bins).stem]
    if isinstance(bins, dict):
        return sorted(bins.keys())[:12]
    return []


def rust_bins(cdir: Path) -> list[str]:
    p = cdir / "Cargo.toml"
    if not p.is_file():
        return []
    text = _read(p)
    return sorted(set(re.findall(r"(?m)^\s*name\s*=\s*\"([^\"]+)\"", text)))[:6]


def go_main(cdir: Path) -> bool:
    for candidate in (cdir / "main.go", cdir / "cmd" / "main.go"):
        if candidate.is_file():
            return True
    cmd = cdir / "cmd"
    if cmd.is_dir():
        try:
            return any(c.is_dir() and (c / "main.go").is_file() for c in cmd.iterdir())
        except OSError:
            return False
    return False


def python_module(cdir: Path, rec: dict) -> tuple[str, bool]:
    """Importable module that PROVABLY comes from this clone.

    A bare name match is not evidence: `types`, `enum`, `api`, `tools` are
    stdlib or unrelated installed packages and produced 45 false "runnable"
    claims on 2026-12-10. So the candidate must (a) come from this repo's own
    metadata, (b) not be a stdlib name, and (c) resolve to a file *inside* the
    clone directory.
    """
    import importlib.util

    names: set[str] = set()
    for fname in ("pyproject.toml", "setup.py", "setup.cfg", "package.json"):
        p = cdir / fname
        if not p.is_file():
            continue
        text = _read(p)
        m = re.search(r'(?m)^\s*name\s*=\s*["\']([^"\']+)', text) or \
            re.search(r'"name"\s*:\s*"([^"]+)"', text)
        if m:
            names.add(m.group(1))
    names.add(rec["repo"])

    candidates: list[str] = []
    for n in names:
        for variant in (n, n.replace("-", "_"), n.split("/")[0], n.split(".")[0]):
            v = variant.strip().lower()
            if v and v not in candidates:
                candidates.append(v)

    base = str(cdir.resolve()).lower()
    for cand in candidates:
        if cand in getattr(sys, "stdlib_module_names", frozenset()):
            continue
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", cand):
            continue
        try:
            spec = importlib.util.find_spec(cand)
        except (ImportError, ValueError, ModuleNotFoundError):
            continue
        if spec is None:
            continue
        origin = getattr(spec, "origin", "") or ""
        if origin and str(Path(origin).resolve()).lower().startswith(base):
            return cand, True
    return "", False


def build_hint(cdir: Path, entry: dict) -> dict:
    """Concrete, safe next step for a repo that is not runnable yet.

    We never install anything automatically (Tier 2). We record the *exact*
    command a human — or the agent with approval — would run, plus the
    package/entry-point identity that makes that command correct.
    """
    hint: dict = {"ecosystem": "", "buildable": False, "install_hint": "",
                  "runtime_declared": ""}
    if (cdir / "pyproject.toml").is_file() or (cdir / "setup.py").is_file() \
            or (cdir / "setup.cfg").is_file():
        hint["ecosystem"] = "python"
        hint["buildable"] = True
        hint["install_hint"] = f'pip install -e "{cdir}"'
        text = _read(cdir / "pyproject.toml") or _read(cdir / "setup.py")
        m = re.search(r'requires-python\s*=\s*["\']([^"\']+)', text) or \
            re.search(r'python_requires\s*=\s*["\']([^"\']+)', text)
        if m:
            hint["runtime_declared"] = "python " + m.group(1)
        return hint
    if (cdir / "package.json").is_file():
        hint["ecosystem"] = "npm"
        try:
            data = json.loads(_read(cdir / "package.json"))
        except Exception:  # noqa: BLE001
            data = {}
        name = data.get("name", "")
        if data.get("bin"):
            hint["buildable"] = True
            hint["install_hint"] = (f"npm install -g {name}" if name
                                    else f"npm install  # in {cdir}")
        hint["runtime_declared"] = (data.get("engines") or {}).get("node", "")
        return hint
    if (cdir / "Cargo.toml").is_file():
        hint["ecosystem"] = "cargo"
        hint["buildable"] = True
        hint["install_hint"] = f'cargo install --path "{cdir}"'
        return hint
    if (cdir / "go.mod").is_file():
        hint["ecosystem"] = "go"
        hint["buildable"] = True
        hint["install_hint"] = f'cd "{cdir}" && go install ./...'
        return hint
    if (cdir / "CMakeLists.txt").is_file():
        hint["ecosystem"] = "cmake"
        hint["buildable"] = True
        hint["install_hint"] = f'cmake -S "{cdir}" -B "{cdir}/build" && cmake --build build'
        return hint
    if (cdir / "pom.xml").is_file():
        hint["ecosystem"] = "maven"
        hint["buildable"] = True
        hint["install_hint"] = f'cd "{cdir}" && mvn -q package'
        return hint
    return hint


def build_hint_from_tarball(core, num: int, entry: dict) -> dict:
    """Build hint for a repo that has a full-source tarball but no clone.

    Reads the tarball's root file list (and one metadata file) on the fly — no
    extraction. Same evidence standard as the clone-based hint.
    """
    hint: dict = {"ecosystem": "", "buildable": False, "install_hint": "",
                  "runtime_declared": ""}
    names_low = {n.lower() for n in core.tarball_root_files(num)}
    if not names_low:
        return hint
    if names_low & {"pyproject.toml", "setup.py", "setup.cfg"}:
        hint["ecosystem"] = "python"
        hint["buildable"] = True
        hint["install_hint"] = f"extract tarball of #{num} then: pip install -e ."
        text = core.tarball_file_text(num, "pyproject.toml") or \
            core.tarball_file_text(num, "setup.py")
        m = re.search(r'requires-python\s*=\s*["\']([^"\']+)', text) or \
            re.search(r'python_requires\s*=\s*["\']([^"\']+)', text)
        if m:
            hint["runtime_declared"] = "python " + m.group(1)
        scripts = re.findall(r"(?m)^\s*([A-Za-z0-9_.-]+)\s*=\s*[\"'][A-Za-z0-9_.]+:"
                             r"[A-Za-z0-9_]", text)
        if scripts:
            entry["entry_points"] = sorted(set(entry["entry_points"] + scripts))[:12]
            entry["evidence"].append(f"console scripts (tarball): {', '.join(scripts[:4])}")
    elif "package.json" in names_low:
        hint["ecosystem"] = "npm"
        try:
            data = json.loads(core.tarball_file_text(num, "package.json") or "{}")
        except Exception:  # noqa: BLE001
            data = {}
        name = data.get("name", "")
        if data.get("bin"):
            hint["buildable"] = True
            hint["install_hint"] = (f"npm install -g {name}" if name
                                    else "extract tarball then: npm install")
        hint["runtime_declared"] = (data.get("engines") or {}).get("node", "")
    elif "cargo.toml" in names_low:
        hint["ecosystem"] = "cargo"
        hint["buildable"] = True
        hint["install_hint"] = f"extract tarball of #{num} then: cargo install --path ."
    elif "go.mod" in names_low:
        hint["ecosystem"] = "go"
        hint["buildable"] = True
        hint["install_hint"] = f"extract tarball of #{num} then: go install ./..."
    elif "cmakelists.txt" in names_low:
        hint["ecosystem"] = "cmake"
        hint["buildable"] = True
        hint["install_hint"] = f"extract tarball of #{num} then: cmake -S . -B build && cmake --build build"
    elif "pom.xml" in names_low:
        hint["ecosystem"] = "maven"
        hint["buildable"] = True
        hint["install_hint"] = f"extract tarball of #{num} then: mvn -q package"
    return hint


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-imports", action="store_true",
                    help="also try importlib.find_spec (slower, more evidence)")
    args = ap.parse_args()

    from brain import repo911_core as core

    index: dict = {}
    if INDEX.is_file():
        try:
            index = json.loads(INDEX.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            index = {}
    out: dict[str, dict] = {}
    for rec in core.manifest():
        num = rec["number"]
        cdir = core.clone_dir(num)
        entry: dict = {
            "number": num,
            "label": rec["label"],
            "category": rec["category"],
            "url": rec["url"],
            "upstream_gone": bool(rec.get("upstream_gone")),
            "clone_present": cdir is not None,
            "clone_path": str(cdir) if cdir else "",
            "package": "",
            "entry_points": [],
            "binary_on_path": "",
            "python_module": "",
            "python_importable": False,
            "index_entries": len((index.get(str(num)) or {}).get("entries") or []),
            "prose_chars": len((index.get(str(num)) or {}).get("text") or ""),
            "ecosystem": "",
            "buildable": False,
            "install_hint": "",
            "runtime_declared": "",
            "level": "metadata-only",
            "evidence": [],
        }
        if rec.get("upstream_gone"):
            entry["level"] = "upstream-gone"
            entry["evidence"].append("GitHub API 404 verified 2026-12-10")
            out[str(num)] = entry
            continue
        # full source archive (single .tar.gz on a 15 GB/USB store) — optional
        tar_entry = core.tarball_ledger().get(str(num)) or {}
        entry["tarball"] = False
        entry["tarball_bytes"] = 0
        if tar_entry.get("file"):
            tp = core.tarball_path(num)
            if tp is not None:
                entry["tarball"] = True
                entry["tarball_bytes"] = int(tar_entry.get("bytes", 0) or 0)
                entry["evidence"].append(f"full-source tarball: {tp.name}")
        if cdir is None:
            if entry["tarball"]:
                hint = build_hint_from_tarball(core, num, entry)
                entry.update(hint)
                if hint["buildable"]:
                    entry["evidence"].append(
                        f"buildable ({hint['ecosystem']}, from tarball): {hint['install_hint']}")
            if entry["index_entries"]:
                entry["level"] = "index"
                entry["evidence"].append(f"{entry['index_entries']} entries in knowledge index")
            elif entry["prose_chars"]:
                entry["level"] = "documented"
                entry["evidence"].append(
                    f"{entry['prose_chars']} chars of searchable README prose")
            out[str(num)] = entry
            continue

        eps = python_entry_points(cdir)
        if eps:
            entry["entry_points"] = eps
            entry["evidence"].append(f"python console scripts: {', '.join(eps[:4])}")
        npm = npm_bins(cdir)
        if npm:
            entry["entry_points"] = sorted(set(entry["entry_points"] + npm))
            entry["evidence"].append(f"npm bins: {', '.join(npm[:4])}")
        rust = rust_bins(cdir)
        if rust:
            entry["evidence"].append(f"cargo package: {rust[0]}")
        if go_main(cdir):
            entry["evidence"].append("go main package present")

        for candidate in dict.fromkeys(entry["entry_points"]):
            if not candidate:
                continue
            found = shutil.which(candidate)
            if not found:
                continue
            low = str(found).lower()
            if "\\windows\\" in low or "\\system32\\" in low:
                continue  # OS binary that happens to share a name — not evidence
            entry["binary_on_path"] = found
            entry["evidence"].append(f"binary on PATH: {candidate} -> {found}")
            break

        hint = build_hint(cdir, entry)
        entry.update(hint)
        if entry["buildable"]:
            entry["evidence"].append(
                f"buildable ({entry['ecosystem']}): {entry['install_hint']}")

        if args.probe_imports:
            module, ok = python_module(cdir, rec)
            entry["python_module"] = module
            entry["python_importable"] = ok
            if ok:
                entry["evidence"].append(f"python module importable: {module}")

        if entry["binary_on_path"] or entry["python_importable"]:
            entry["level"] = "runnable"
        elif entry["index_entries"]:
            entry["level"] = "index"
        elif entry["prose_chars"]:
            entry["level"] = "documented"
            entry["evidence"].append(f"{entry['prose_chars']} chars of searchable README prose")
        else:
            entry["level"] = "source-only"
        out[str(num)] = entry

    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")

    counts = Counter(v["level"] for v in out.values())
    print(f"CAPABILITIES.json -> {OUT} ({len(out)} repos)")
    for level, n in counts.most_common():
        print(f"  {level:14} {n}")
    runnable = [v for v in out.values() if v["level"] == "runnable"]
    if runnable:
        print("runnable examples:",
              ", ".join(f"#{v['number']} {v['label'][:20]}" for v in runnable[:6]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
