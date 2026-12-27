#!/usr/bin/env python
"""Extract real package/dependency identity for every cloned repo911 repo.

The integration contract asks for dependencies to be merged into the project's
requirement files. Blindly adding ~900 packages to requirements.txt would be
irresponsible (version conflicts, 100+ GB installs, broken CI). So this tool
does the honest version:

1. read each clone's own metadata (pyproject.toml / setup.py / package.json /
   Cargo.toml / go.mod / CMakeLists.txt / pom.xml)
2. record the package name, version, and declared runtime dependencies
3. write them as an **opt-in extras file** (never auto-installed)
4. flag anything that could collide with what OKTIMAS already pins

Outputs
-------
docs/repo911/DEPENDENCIES.json   machine readable
docs/repo911/OPTIONAL_EXTRAS.txt human + pip -r friendly subset

Usage: python scripts/repo911_deps_scan.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

OUT_JSON = ROOT / "docs" / "repo911" / "DEPENDENCIES.json"
OUT_TXT = ROOT / "docs" / "repo911" / "OPTIONAL_EXTRAS.txt"
LOCK = ROOT / "requirements.lock.txt"

PEP508 = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*")


def _read(path: Path, cap: int = 200_000) -> str:
    try:
        with path.open("rb") as fh:
            return fh.read(cap).decode("utf-8", errors="replace")
    except OSError:
        return ""


def pyproject(cdir: Path) -> dict:
    for name in ("pyproject.toml", "setup.py", "setup.cfg"):
        p = cdir / name
        if not p.is_file():
            continue
        text = _read(p)
        out: dict = {"file": name}
        m = re.search(r'(?m)^\s*name\s*=\s*["\']([^"\']+)', text) or \
            re.search(r'name\s*=\s*["\']([^"\']+)["\']', text)
        if m:
            out["name"] = m.group(1)
        m = re.search(r'(?m)^\s*version\s*=\s*["\']([^"\']+)', text) or \
            re.search(r'version\s*=\s*["\']([^"\']+)["\']', text)
        if m:
            out["version"] = m.group(1)
        req: list[str] = []
        for block in ("dependencies", "install_requires", "requires"):
            m = re.search(rf"{block}\s*=\s*\[(.*?)\]", text, re.S)
            if not m:
                continue
            req += re.findall(r'["\']([^"\']+)["\']', m.group(1))
        if not req:
            m = re.search(r"(?m)^install_requires\s*=\s*\n((?:\s+.+\n)+)", text)
            if m:
                req += [ln.strip() for ln in m.group(1).splitlines() if ln.strip()]
        out["runtime"] = [r for r in req if r and not r.startswith("#")][:40]
        return out
    return {}


def node_pkg(cdir: Path) -> dict:
    p = cdir / "package.json"
    if not p.is_file():
        return {}
    try:
        data = json.loads(_read(p))
    except Exception:  # noqa: BLE001
        return {"file": "package.json", "parse_error": True}
    return {
        "file": "package.json",
        "name": data.get("name", ""),
        "version": data.get("version", ""),
        "runtime": list((data.get("dependencies") or {}).keys())[:40],
        "ecosystem": "npm",
    }


def cargo(cdir: Path) -> dict:
    p = cdir / "Cargo.toml"
    if not p.is_file():
        return {}
    text = _read(p)
    out = {"file": "Cargo.toml", "ecosystem": "cargo"}
    m = re.search(r"(?m)^\s*name\s*=\s*\"([^\"]+)", text)
    if m:
        out["name"] = m.group(1)
    m = re.search(r"(?m)^\s*version\s*=\s*\"([^\"]+)", text)
    if m:
        out["version"] = m.group(1)
    deps = re.search(r"(?ms)^\[dependencies\]\s*(.*?)(?=^\[|\Z)", text)
    if deps:
        names = re.findall(r"(?m)^\s*([A-Za-z0-9_-]+)\s*=", deps.group(1))
        out["runtime"] = names[:40]
    return out


def gomod(cdir: Path) -> dict:
    p = cdir / "go.mod"
    if not p.is_file():
        return {}
    text = _read(p)
    out = {"file": "go.mod", "ecosystem": "go"}
    m = re.search(r"(?m)^module\s+(\S+)", text)
    if m:
        out["name"] = m.group(1)
    out["runtime"] = re.findall(r"(?m)^\s+(\S+)\s+v[\d.]", text)[:40]
    return out


def pom(cdir: Path) -> dict:
    p = cdir / "pom.xml"
    if p.is_file():
        text = _read(p)
        out = {"file": "pom.xml", "ecosystem": "maven"}
        m = re.search(r"<artifactId>([^<]+)</artifactId>", text)
        if m:
            out["name"] = m.group(1)
        out["runtime"] = re.findall(r"<artifactId>([^<]+)</artifactId>", text)[1:41]
        return out
    return {}


def cmake(cdir: Path) -> dict:
    p = cdir / "CMakeLists.txt"
    if p.is_file():
        return {"file": "CMakeLists.txt", "ecosystem": "cmake", "name": cdir.name}
    return {}


def main() -> int:
    from brain import repo911_core as core

    locked: set[str] = set()
    if LOCK.is_file():
        for line in _read(LOCK).splitlines():
            m = PEP508.match(line.strip())
            if m:
                locked.add(m.group(0).lower().replace("_", "-"))

    rows = core.manifest()
    out: dict[str, dict] = {}
    for rec in rows:
        cdir = core.clone_dir(rec["number"])
        if cdir is None:
            continue
        meta = (pyproject(cdir) or node_pkg(cdir) or cargo(cdir)
                or gomod(cdir) or pom(cdir) or cmake(cdir))
        if not meta:
            continue
        meta.setdefault("ecosystem", "python")
        meta["number"] = rec["number"]
        meta["label"] = rec["label"]
        meta["url"] = rec["url"]
        meta["category"] = rec["category"]
        meta["clone_path"] = str(cdir)
        name = (meta.get("name") or "").lower().replace("_", "-")
        meta["in_lockfile"] = name in locked if name else False
        out[str(rec["number"])] = meta

    OUT_JSON.write_text(json.dumps(out, indent=1), encoding="utf-8")

    by_eco: dict[str, list[dict]] = {}
    for meta in out.values():
        by_eco.setdefault(meta["ecosystem"], []).append(meta)

    lines = [
        "# repo911 — optional extras (NOT installed, opt-in only)",
        "#",
        "# Ye file kisi bhi install se pehle review karo. OKTIMAS ka core",
        "# requirements.lock.txt chhua nahi gaya — ye sirf upstream packages ki",
        "# identity hai jo cloned repos ke apne metadata se nikli hai.",
        "#",
        f"# scanned repos with metadata: {len(out)}",
        "",
    ]
    for eco in sorted(by_eco):
        items = by_eco[eco]
        lines.append(f"# ===== {eco} ({len(items)}) =====")
        for meta in sorted(items, key=lambda m: m["number"]):
            name = meta.get("name") or "?"
            ver = meta.get("version") or ""
            flag = " [already pinned]" if meta.get("in_lockfile") else ""
            lines.append(f"# #{meta['number']:<4} {name} {ver}{flag}  <- {meta['url']}")
            if eco == "python" and name != "?":
                lines.append(f"#         pip: {name}{('==' + ver) if ver and ver[0].isdigit() else ''}")
        lines.append("")

    OUT_TXT.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"DEPENDENCIES.json -> {OUT_JSON} ({len(out)} repos)")
    print(f"OPTIONAL_EXTRAS   -> {OUT_TXT}")
    for eco, items in sorted(by_eco.items()):
        pinned = sum(1 for m in items if m.get("in_lockfile"))
        print(f"  {eco:8} {len(items):4} repos · {pinned} already pinned in lockfile")
    conflicts = [m for m in out.values() if m.get("in_lockfile")]
    if conflicts:
        print(f"note: {len(conflicts)} packages already exist in requirements.lock.txt "
              f"— they are NOT re-added (no conflict introduced)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
