"""OKTIMAS ecosystem audit — 1,189-repo programme truth check.

Kya karta hai (read-only truth, kuch invent nahi karta):

1. Hassan ki raw list (brain/data/user_list_1189_part*.tsv) validate karta hai:
   nums 1..N complete, URLs unique, GitHub shape sahi.
2. Canonical manifest likhta hai (brain/data/ecosystem_manifest_1189.json).
3. Existing integration evidence dhoondta hai: brain/, tools/, integrations/,
   tests/, scripts/ me maujood har file me GitHub URL scan (ek hi pass).
4. Installed Python distributions se match karta hai (PEP503 normalise).
5. Status deta hai: integrated / dependency-ready / pending (+ evidence).
6. docs/ECOSYSTEM_COVERAGE_1189.md report + JSON summary likhta hai.

Usage:
    python scripts/ecosystem_audit.py            # build + scan + report
    python scripts/ecosystem_audit.py --no-write # sirf summary print
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from importlib import metadata
from pathlib import Path
from typing import Any, Dict, List, Set, Tuple

BASE = Path(__file__).resolve().parents[1]
DATA = BASE / "brain" / "data"
PARTS = sorted(DATA.glob("user_list_1189_part*.tsv"))
MANIFEST = DATA / "ecosystem_manifest_1189.json"
BLOCKED = DATA / "ecosystem_license_blocked.json"
REPORT = BASE / "docs" / "ECOSYSTEM_COVERAGE_1189.md"
SCAN_DIRS = ["brain", "tools", "integrations", "tests", "scripts"]
EXPECTED_TOTAL = 1189

URL_RE = re.compile(r"github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+)", re.IGNORECASE)


def _norm(name: str) -> str:
    """PEP503-ish normalisation for package/repo comparison."""
    return re.sub(r"[^a-z0-9]+", "", name.lower())


def parse_parts() -> Tuple[List[Dict[str, Any]], List[str]]:
    rows: List[Dict[str, Any]] = []
    problems: List[str] = []
    for part in PARTS:
        text = part.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            cells = line.split("|")
            if len(cells) < 3:
                problems.append(f"{part.name}:{lineno} bad row: {line[:80]!r}")
                continue
            num_s, name, url = cells[0].strip(), cells[1].strip(), cells[2].strip()
            note = cells[3].strip() if len(cells) > 3 else ""
            if not num_s.isdigit():
                problems.append(f"{part.name}:{lineno} non-numeric num {num_s!r}")
                continue
            m = URL_RE.match(url) or re.search(URL_RE, url)
            if not m:
                problems.append(f"{part.name}:{lineno} no github url: {url!r}")
                continue
            owner, repo = m.group(1), m.group(2)
            rows.append({
                "num": int(num_s),
                "name": name,
                "url": f"https://github.com/{owner}/{repo}",
                "slug": f"{owner}/{repo}",
                "note": note,
                "source_part": part.name,
            })
    return rows, problems


def validate(rows: List[Dict[str, Any]], problems: List[str]) -> Dict[str, Any]:
    nums = [r["num"] for r in rows]
    dup_nums = sorted({n for n in nums if nums.count(n) > 1})
    urls = [r["slug"].casefold() for r in rows]
    dup_urls = sorted({u for u in urls if urls.count(u) > 1})
    missing = [n for n in range(1, EXPECTED_TOTAL + 1) if n not in set(nums)]
    extra = sorted(set(nums) - set(range(1, EXPECTED_TOTAL + 1)))
    return {
        "rows": len(rows),
        "expected": EXPECTED_TOTAL,
        "complete": len(rows) == EXPECTED_TOTAL and not missing and not dup_nums,
        "duplicate_numbers": dup_nums,
        "duplicate_urls": dup_urls,
        "missing_numbers": missing[:50],
        "missing_count": len(missing),
        "out_of_range": extra,
        "parse_problems": problems[:20],
        "parse_problem_count": len(problems),
    }


def scan_existing_urls() -> Dict[str, List[str]]:
    """slug(casefold) -> [relative file paths that mention it]."""
    found: Dict[str, List[str]] = {}
    for dirname in SCAN_DIRS:
        root = BASE / dirname
        if not root.is_dir():
            continue
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() not in {".py", ".json", ".md", ".txt", ".toml", ".cfg", ".yaml", ".yml", ".ts", ".js", ".mjs"}:
                continue
            if "__pycache__" in path.parts or "node_modules" in path.parts:
                continue
            try:
                size = path.stat().st_size
                if size > 2_000_000:
                    continue
                # OneDrive/Files-On-Demand: cloud-only files ko padhna = slow +
                # disk hydrate. Inhe skip karo (audit ko hydrate ki zaroorat nahi).
                attrs = getattr(path.stat(), "st_file_attributes", 0)
                if attrs & 0x00001000 or attrs & 0x00400000:  # OFFLINE / RECALL_ON_DATA_ACCESS
                    continue
            except OSError:
                continue
            # Memory-safe read: small files direct, big-ish files in chunks.
            texts = []
            try:
                if size <= 300_000:
                    texts.append(path.read_text(encoding="utf-8", errors="ignore"))
                else:
                    with path.open("rb") as fh:
                        carry = ""
                        while True:
                            chunk = fh.read(131_072)
                            if not chunk:
                                break
                            piece = carry + chunk.decode("utf-8", errors="ignore")
                            texts.append(piece[:-200] if len(piece) > 200 else "")
                            carry = piece[-200:]
                        if carry:
                            texts.append(carry)
            except (OSError, MemoryError):
                continue
            text = "".join(texts)
            if "github.com" not in text:
                continue
            for m in URL_RE.finditer(text):
                slug = f"{m.group(1)}/{m.group(2)}".casefold()
                bucket = found.setdefault(slug, [])
                rel = str(path.relative_to(BASE)).replace("\\", "/")
                if len(bucket) < 12 and rel not in bucket:
                    bucket.append(rel)
    return found


def installed_distributions() -> Dict[str, str]:
    """normalised distribution name -> version."""
    out: Dict[str, str] = {}
    for dist in metadata.distributions():
        try:
            name = dist.metadata["Name"]
            if name:
                out[_norm(name)] = dist.version or ""
        except Exception:
            continue
    return out


def repo_package_guess(row: Dict[str, Any]) -> str:
    repo = row["slug"].split("/", 1)[1]
    base = repo.lower().removesuffix(".py")
    base = re.sub(r"^python[-_]?", "", base)
    return _norm(base)


def load_blocked() -> Dict[int, Dict[str, Any]]:
    try:
        data = json.loads(BLOCKED.read_text(encoding="utf-8"))
        return {int(row["num"]): row for row in data.get("blocked", []) if "num" in row}
    except Exception:
        return {}


def load_install_blocked() -> Dict[int, Dict[str, Any]]:
    try:
        data = json.loads(BLOCKED.read_text(encoding="utf-8"))
        return {int(row["num"]): row for row in data.get("install_blocked", []) if "num" in row}
    except Exception:
        return {}


def classify(rows: List[Dict[str, Any]], existing: Dict[str, List[str]],
             dists: Dict[str, str]) -> List[Dict[str, Any]]:
    out: List[Dict[str, Any]] = []
    blocked = load_blocked()
    install_blocked = load_install_blocked()
    for row in rows:
        slug_cf = row["slug"].casefold()
        files = existing.get(slug_cf, [])
        strong = [f for f in files if _is_strong_evidence(f)]
        weak = [f for f in files if not _is_strong_evidence(f)]
        guess = repo_package_guess(row)
        version = dists.get(guess)
        if row["num"] in blocked:
            gate = blocked[row["num"]]
            status = "blocked-license"
            evidence = [f"license gate: {gate.get('license', '?')} — {gate.get('reason', '')[:120]}"]
        elif row["num"] in install_blocked:
            gate = install_blocked[row["num"]]
            status = "blocked-install"
            evidence = [f"install block: {gate.get('reason', '')[:120]}"]
        elif strong:
            status, evidence = "integrated", strong[:6]
        elif version is not None:
            status, evidence = "dependency-ready", [f"pip:{guess}=={version}"]
        elif weak:
            status, evidence = "registered-only", weak[:4]
        else:
            status, evidence = "pending", []
        out.append({**row, "status": status, "evidence": evidence,
                    "strong_evidence": strong[:6], "weak_evidence": weak[:4],
                    "package_guess": guess, "package_version": version})
    return out


_STRONG_RE = re.compile(
    r"^(brain/(?:[^/]*(?:integration|layer|_kit|_tool|bridge)[^/]*\.py|repo\d+_[^/]*\.py))"
    r"|^(integrations/)|^(tests/test_repo)"
)
_WEAK_RE = re.compile(r"^(brain/data/)|^(brain/wave_repos)|^(brain/empire_repo_manifest)|"
                      r"^(brain/all_requested_repos)|^(tools/wave\d+_registry)")


def _is_strong_evidence(rel: str) -> bool:
    if _WEAK_RE.match(rel):
        return False
    return bool(_STRONG_RE.match(rel))


def build_summary(items: List[Dict[str, Any]], validation: Dict[str, Any]) -> Dict[str, Any]:
    counts: Dict[str, int] = {}
    for item in items:
        counts[item["status"]] = counts.get(item["status"], 0) + 1
    total = len(items) or 1
    return {
        "ok": validation["complete"],
        "generated_from": [p.name for p in PARTS],
        "validation": validation,
        "counts": counts,
        "progress_percent": round(100.0 * counts.get("integrated", 0) / total, 2),
        "ready_percent": round(100.0 * (counts.get("integrated", 0) + counts.get("dependency-ready", 0)) / total, 2),
        "total": total,
    }


def write_outputs(items: List[Dict[str, Any]], summary: Dict[str, Any]) -> None:
    payload = {
        "note": "Canonical 1,189-repo programme manifest. Status is evidence-based: "
                "'integrated' = a code file in this repo references the upstream URL; "
                "'dependency-ready' = the upstream Python distribution is installed; "
                "'pending' = no evidence yet. Nothing is marked done without evidence.",
        "sha256_slugs": hashlib.sha256(
            "\n".join(i["slug"].casefold() for i in items).encode("utf-8")).hexdigest(),
        "summary": summary,
        "repos": items,
    }
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")

    counts = summary["counts"]
    pending = [i for i in items if i["status"] == "pending"]
    dep = [i for i in items if i["status"] == "dependency-ready"]
    done = [i for i in items if i["status"] == "integrated"]
    lines = [
        "# OKTIMAS — Ecosystem Coverage (1,189 repos)",
        "",
        f"Generated by `scripts/ecosystem_audit.py`. Manifest: `brain/data/ecosystem_manifest_1189.json`.",
        "",
        "## Truth summary",
        "",
        f"- Total repos: **{summary['total']}**",
        f"- Already integrated (module/test evidence): **{counts.get('integrated', 0)}**",
        f"- Dependency-ready (upstream pip package installed): **{counts.get('dependency-ready', 0)}**",
        f"- Registered-only (memory/spec mention, no module yet): **{counts.get('registered-only', 0)}**",
        f"- Blocked by license gate (no code copied): **{counts.get('blocked-license', 0)}**",
        f"- Blocked by install (py3.15 wheel missing): **{counts.get('blocked-install', 0)}**",
        f"- Pending: **{counts.get('pending', 0)}**",
        f"- Mission progress (integrated / total): **{summary['progress_percent']}%**",
        f"- Ready (integrated + dependency-ready): **{summary['ready_percent']}%**",
        "",
        "## Validation",
        "",
        f"- Rows parsed: {summary['validation']['rows']} / {summary['validation']['expected']}",
        f"- Complete: **{summary['validation']['complete']}**",
        f"- Duplicate numbers: {summary['validation']['duplicate_numbers']}",
        f"- Duplicate URLs: {summary['validation']['duplicate_urls']}",
        f"- Parse problems: {summary['validation']['parse_problem_count']}",
        "",
        "## Dependency-ready repos (first 40)",
        "",
        "| # | Repo | Package | Evidence |",
        "|---|------|---------|----------|",
    ]
    for r in dep[:40]:
        lines.append(f"| {r['num']} | {r['name']} | `{r['package_guess']}` | {r['evidence'][0] if r['evidence'] else ''} |")
    lines += ["", "## Integrated repos (first 60)", "",
              "| # | Repo | Evidence files |", "|---|------|----------------|"]
    for r in done[:60]:
        lines.append(f"| {r['num']} | {r['name']} | {', '.join('`'+e+'`' for e in r['evidence'][:3])} |")
    lines += ["", "## Pending queue (first 40, exact user order)", "",
              "| # | Repo | URL |", "|---|------|-----|"]
    for r in pending[:40]:
        lines.append(f"| {r['num']} | {r['name']} | {r['url']} |")
    lines += ["", "_Status is evidence-based only. Nothing is claimed done without a code reference or an installed package._", ""]
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(lines), encoding="utf-8")


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="OKTIMAS 1,189-repo ecosystem audit")
    ap.add_argument("--no-write", action="store_true", help="print summary only")
    args = ap.parse_args(argv)

    rows, problems = parse_parts()
    validation = validate(rows, problems)
    rows.sort(key=lambda r: r["num"])
    existing = scan_existing_urls()
    dists = installed_distributions()
    items = classify(rows, existing, dists)
    summary = build_summary(items, validation)
    if not args.no_write:
        write_outputs(items, summary)
    print(json.dumps(summary, ensure_ascii=False, indent=1))
    if not validation["complete"]:
        print("VALIDATION FAILED — manifest incomplete", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
