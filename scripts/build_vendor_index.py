#!/usr/bin/env python3
"""Build the 650d **vendor / capability index** from the clones on disk.

The native tier (`brain/empire_<slug>_integration.py`) never copies upstream
code.  This index is the next tier: it records *facts* about each cloned repo —
its licence, dominant language, manifests, entrypoints and whether vendoring is
legally plausible — so OKTIMAS can make a licence-aware decision before any
future vendoring, and so the agent can answer "what is in this repo" without a
network call.

Nothing upstream is copied.  Every field is read from files that are already in
the clone; a value that cannot be proven is left empty and the licence class is
`unknown` — never invented.

    python scripts/build_vendor_index.py --check
    python scripts/build_vendor_index.py
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from brain import user_batch_650d as ub  # noqa: E402

OUT = ROOT / "brain" / "data" / "empire_vendor_650d.json"
STATE = ROOT / "repo_sync" / "state" / "clone_650d.json"
LIST_ID = "650d"

SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", "vendor", "dist", "build",
             ".venv", "venv", "__pycache__", ".next", ".nuxt", "target",
             "coverage", ".idea", ".gradle", "Pods", "DerivedData"}
MAX_FILES = 4000

MANIFESTS = ("package.json", "pyproject.toml", "setup.py", "setup.cfg",
             "Cargo.toml", "go.mod", "pubspec.yaml", "build.gradle",
             "build.gradle.kts", "pom.xml", "composer.json", "Gemfile",
             "CMakeLists.txt", "Makefile", "action.yml", "action.yaml",
             "flake.nix", "deno.json", "mix.exs", "Package.swift",
             "*.csproj", "*.fsproj", "*.gemspec", "*.sln", "*.cabal")

# licence signature -> (spdx, class)
LICENCE_RULES = (
    ("apache license", "Apache-2.0", "permissive-attribution"),
    ("mit license", "MIT", "permissive-attribution"),
    ("permission is hereby granted, free of charge", "MIT", "permissive-attribution"),
    ("redistribution and use in source and binary forms", "BSD-3-Clause", "permissive-attribution"),
    ("gnu affero general public license", "AGPL-3.0", "strong-copyleft-review"),
    ("gnu lesser general public license", "LGPL-3.0", "weak-copyleft-review"),
    ("gnu general public license", "GPL-3.0", "strong-copyleft-review"),
    ("mozilla public license", "MPL-2.0", "weak-copyleft-review"),
    ("the unlicense", "Unlicense", "public-domain"),
    ("cc0 1.0", "CC0-1.0", "public-domain"),
    ("isc license", "ISC", "permissive-attribution"),
    ("creative commons attribution 4.0", "CC-BY-4.0", "permissive-attribution"),
    ("eclipse public license", "EPL-2.0", "weak-copyleft-review"),
)

LANG_BY_EXT = {
    ".py": "Python", ".js": "JavaScript", ".mjs": "JavaScript", ".cjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript", ".jsx": "JavaScript", ".go": "Go",
    ".rs": "Rust", ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".rb": "Ruby", ".php": "PHP", ".cs": "C#", ".c": "C", ".h": "C",
    ".cpp": "C++", ".cc": "C++", ".hpp": "C++", ".swift": "Swift",
    ".dart": "Dart", ".lua": "Lua", ".vim": "Vim script", ".sh": "Shell",
    ".ps1": "PowerShell", ".md": "Markdown", ".yml": "YAML", ".yaml": "YAML",
    ".tf": "HCL", ".hcl": "HCL", ".zig": "Zig", ".ex": "Elixir", ".exs": "Elixir",
    ".scala": "Scala", ".hs": "Haskell", ".ml": "OCaml", ".jl": "Julia",
}


def _class_for(spdx: str) -> str:
    for _needle, rule_spdx, cls in LICENCE_RULES:
        if rule_spdx == spdx:
            return cls
    return "unknown"


def _find_licence(root: Path) -> tuple[str, str, str]:
    """-> (spdx, file, confidence).  Confidence is text-match or unknown."""
    names = ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENCE", "COPYING",
             "COPYING.md", "LICENSE-MIT", "LICENSE-APACHE")
    cands = [root / n for n in names if (root / n).is_file()]
    lic_dir = root / "LICENSES"
    if lic_dir.is_dir():
        cands += [p for p in lic_dir.glob("*") if p.is_file()][:5]
    for path in cands:
        try:
            head = path.read_text(encoding="utf-8", errors="ignore")[:20000].lower()
        except Exception:
            continue
        for needle, spdx, _cls in LICENCE_RULES:
            if needle in head:
                return spdx, str(path.relative_to(root)).replace("\\", "/"), "text-match"
    return "", "", "unknown"


def _manifest_facts(root: Path) -> tuple[list, list, str]:
    """Manifests found (depth<=3), entrypoints, and a short package name."""
    manifests, entry = [], []
    pkg_name = ""
    for path in root.rglob("*"):
        rel_parts = path.relative_to(root).parts
        if any(p in SKIP_DIRS for p in rel_parts):
            continue
        if len(rel_parts) > 3 or not path.is_file():
            continue
        name = path.name
        if not (name in MANIFESTS or name.endswith((".csproj", ".fsproj", ".gemspec", ".cabal"))):
            continue
        manifests.append(str(path.relative_to(root)).replace("\\", "/"))
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")[:8000]
        except Exception:
            continue
        if name == "package.json":
            try:
                data = json.loads(text)
            except Exception:
                data = {}
            if not pkg_name:
                pkg_name = str(data.get("name") or "")
            for key in ("main", "module", "types"):
                if data.get(key):
                    entry.append(f"package.json:{key}={data[key]}")
            for b in (data.get("bin") or {}) if isinstance(data.get("bin"), dict) else {}:
                entry.append(f"bin:{b}")
            scripts = data.get("scripts") or {}
            for key in ("build", "start", "test"):
                if isinstance(scripts, dict) and scripts.get(key):
                    entry.append(f"script:{key}")
        elif name == "pyproject.toml":
            m = re.search(r"^\s*name\s*=\s*[\"']([^\"']+)", text, re.M)
            if m and not pkg_name:
                pkg_name = m.group(1)
            for m in re.finditer(r"^([A-Za-z0-9_.-]+)\s*=\s*[\"']([^\"']+)[\"']", text, re.M):
                if ":" in m.group(2):
                    entry.append(f"console_script:{m.group(1)}")
        elif name == "Cargo.toml":
            m = re.search(r"^\s*name\s*=\s*[\"']([^\"']+)", text, re.M)
            if m and not pkg_name:
                pkg_name = m.group(1)
            entry += [f"cargo_bin:{b}" for b in re.findall(r"\[\[bin\]\][\s\S]{0,120}?name\s*=\s*[\"']([^\"']+)", text)]
        elif name == "go.mod":
            m = re.search(r"^module\s+(\S+)", text, re.M)
            if m and not pkg_name:
                pkg_name = m.group(1)
        elif name == "pubspec.yaml":
            m = re.search(r"^name:\s*(\S+)", text, re.M)
            if m and not pkg_name:
                pkg_name = m.group(1)
        elif name in ("action.yml", "action.yaml"):
            entry.append("github-action")
        elif name == "setup.py":
            for m in re.finditer(r"[\"']([A-Za-z0-9_.-]+)\s*=\s*([A-Za-z0-9_.:]+)", text):
                entry.append(f"entry_point:{m.group(1)}")
    return manifests[:12], entry[:12], pkg_name


def scan(slug: str, rec: dict) -> dict:
    root = Path(rec.get("dir") or "")
    out = {
        "slug": slug,
        "clone_dir": str(root),
        "clone_phase": rec.get("phase", ""),
        "available_locally": bool(rec.get("phase") == "source" and root.is_dir()),
        "license": "",
        "license_file": "",
        "license_confidence": "unknown",
        "vendoring": "unknown",
        "language": "",
        "languages": {},
        "file_count": 0,
        "size_kb": 0,
        "manifests": [],
        "entrypoints": [],
        "package_name": "",
        "readme": "",
        "readme_heading": "",
    }
    if not root.is_dir():
        out["read_error"] = "clone dir missing"
        return out
    if rec.get("phase") != "source":
        out["read_error"] = "metadata-only clone (no working tree)"
        return out

    spdx, lic_file, conf = _find_licence(root)
    out.update({"license": spdx, "license_file": lic_file,
                "license_confidence": conf, "vendoring": _class_for(spdx) if spdx else "unknown"})

    exts: Counter = Counter()
    files = 0
    size = 0
    for path in root.rglob("*"):
        rel = path.relative_to(root).parts
        if any(p in SKIP_DIRS for p in rel):
            continue
        if not path.is_file():
            continue
        files += 1
        try:
            size += path.stat().st_size
        except Exception:
            pass
        exts[path.suffix.lower()] += 1
        if files >= MAX_FILES:
            break
    out["file_count"] = files
    out["size_kb"] = int(size / 1024)
    langs = {LANG_BY_EXT[e]: n for e, n in exts.most_common(40) if e in LANG_BY_EXT}
    out["languages"] = dict(sorted(langs.items(), key=lambda kv: -kv[1])[:8])
    out["language"] = next(iter(out["languages"]), "")

    manifests, entry, pkg = _manifest_facts(root)
    out["manifests"], out["entrypoints"], out["package_name"] = manifests, entry, pkg

    for name in ("README.md", "README.rst", "README.txt", "README", "readme.md"):
        p = root / name
        if p.is_file():
            out["readme"] = name
            try:
                for line in p.read_text(encoding="utf-8", errors="ignore").splitlines()[:40]:
                    s = line.strip()
                    if s.startswith("#") and len(s) > 1:
                        out["readme_heading"] = s.lstrip("# ").strip()[:160]
                        break
            except Exception:
                pass
            break
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    ledger = json.loads(STATE.read_text(encoding="utf-8"))
    repos = ledger.get("repos") or {}
    rows = {r["slug"]: r for r in ub.repo_rows()}

    records = []
    for slug in sorted(rows):
        rec = repos.get(slug) or {}
        item = scan(slug, rec)
        item["user_num"] = rows[slug]["num"]
        item["domain"] = ub.domain_for(rows[slug]["num"])
        records.append(item)

    vend = Counter(r["vendoring"] for r in records)
    langs = Counter(r["language"] or "unknown" for r in records)
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "list_id": LIST_ID,
        "count": len(records),
        "available_locally": sum(1 for r in records if r["available_locally"]),
        "counts": {"vendoring": dict(vend), "language": dict(langs.most_common(15))},
        "repos": {r["slug"]: r for r in records},
    }
    print(f"scanned {len(records)} | source clones {payload['available_locally']}"
          f" | vendoring {dict(vend)}")
    if args.check:
        print("check only: nothing written")
        return 0
    OUT.write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
