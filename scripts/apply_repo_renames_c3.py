"""Apply verified GitHub renames to a repo catalog (wave D = C3, wave E = C4).

Renames `docs/repo_url_check_<wave>.json` se aate hain (301/302 redirects) plus
hand-verified MANUAL fixes. Dead upstream (404) entries chhedte nahi — report me
list ho jate hain.

Usage:
    python -B scripts/apply_repo_renames_c3.py                 # wave D
    python -B scripts/apply_repo_renames_c3.py --wave c4       # wave E
    python -B scripts/apply_repo_renames_c3.py --wave c4 --dry-run
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from apply_pypi_c3 import WAVES as PYPI_WAVES  # noqa: E402

BRAIN = os.path.join(BASE, "brain")
DOCS = os.path.join(BASE, "docs")

# Manual fixes jo audit se nahi mile (num -> canonical repo).
MANUAL = {
    "c3": {"689": "Tiledesk/tiledesk"},
    "c4": {},
    "g": {
        # Original repo deleted/renamed upstream (404 confirm kiya gaya).
        # Exact same project jahan mila wahan point kiya; warna nearest same-org repo.
        "92": "MME-Benchmarks/Video-MME",        # org MME-Benchmark -> MME-Benchmarks
        "487": "nevermined-io/payments",          # nevermined-io/nevermined -> payments SDK
        "493": "moov-io/ach",                     # moovfinancial/moov deleted; Moov ACH core
        "494": "LerianStudio/midaz-sdk-golang",   # LerianStudio/midaz deleted; SDK remains
    },
}
# Upstream deleted (404, koi redirect nahi) — URL jaisa hai waisa rakha.
DEAD = {
    "c3": {"469": "AutoCodeRover/AutoCodeRover",
           "586": "twopirllc/pandas-ta",
           "913": "Stability-AI/stablediffusion"},
    "c4": {},
    "g": {},
}
TITLE = {
    "c3": "Repo URL Audit — Wave D (entries 351-1061)",
    "c4": "Repo URL Audit — Wave E (entries 1062-1626)",
    "g": "Repo URL Audit — Wave G (user-provided repo list, new integrations)",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=sorted(PYPI_WAVES), default="c3")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    wave = args.wave
    cfg = PYPI_WAVES[wave]
    catalog = importlib.import_module(cfg["catalog_module"])
    builder = importlib.import_module(cfg["wave_builder"])
    from apply_pypi_c3 import write_catalog

    check_path = os.path.join(DOCS, "repo_url_check_%s.json" % wave)
    audit_path = os.path.join(DOCS, "REPO_URL_AUDIT_%s.md" % wave.upper())
    manual = MANUAL[wave]
    dead = DEAD[wave]

    with open(check_path, encoding="utf-8") as fh:
        checks = json.load(fh).get("rows", {})

    rows = [tuple(r) for r in catalog.CATALOG]
    patched = []
    moved = []
    for num, name, slug, repo, lic, pip, module, env, kind in rows:
        entry = checks.get(str(num)) or {}
        final = (entry.get("final") or "").strip()
        new_repo = repo
        if str(num) in manual:
            new_repo = manual[str(num)]
        elif entry.get("status") in (200, 301, 302) and final and final.lower() != repo.lower():
            new_repo = final
        if new_repo != repo:
            moved.append((num, name, slug, repo, new_repo))
            patched.append((num, name, slug, new_repo, lic, pip, module, env, kind))
        else:
            patched.append((num, name, slug, repo, lic, pip, module, env, kind))

    print("renames applied: %d" % len(moved))
    for num, name, slug, old, new in moved[:10]:
        print("  %s %s: %s -> %s" % (num, name, old, new))
    if args.dry_run:
        return 0

    write_catalog(patched, cfg["catalog_file"], cfg["catalog_doc"])

    fixed = 0
    for num, name, slug, old, new in moved:
        path = os.path.join(BRAIN, slug + "_integration.py")
        if not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        if "https://github.com/" + old in text:
            text = text.replace("https://github.com/" + old, "https://github.com/" + new)
            with open(path, "w", encoding="utf-8", newline="\n") as fh:
                fh.write(text)
            fixed += 1

    with open(builder.WAVE_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(builder.build_wave_module(patched))
    builder.update_registry()
    builder.build_tracker(patched)

    # Audit history: har woh entry jahan check-time repo ab catalog se different hai
    # (chahe pehle apply ho chuka ho ya ab). Is se rerun par bhi poora record rehta hai.
    by_num = {str(r[0]): r for r in rows}
    hist = []
    for num, entry in checks.items():
        cur = by_num.get(num)
        if not cur:
            continue
        orig = (entry.get("repo") or "").strip()
        if orig and orig.lower() != cur[3].lower():
            hist.append((num, cur[1], cur[2], orig, cur[3]))
    hist.sort(key=lambda h: int(h[0]))
    gone = [k for k, v in checks.items()
            if v.get("status") == 404 and k not in {h[0] for h in hist}]

    lines = [
        "# " + TITLE[wave],
        "",
        "Generated by `scripts/verify_repo_urls_c3.py --wave %s` + "
        "`scripts/apply_repo_renames_c3.py --wave %s`." % (wave, wave),
        "",
        "## Result",
        "",
        "- Checked: **%d**" % len(checks),
        "- Live (HTTP 200): **%d**" % sum(1 for v in checks.values() if v.get("status") == 200),
        "- Renamed upstream (canonical URL applied): **%d**" % len(hist),
        "- Deleted upstream (404, kept as-is): **%d**" % len(gone),
        "- Bridge files URL-updated: **%d**" % fixed,
        "",
        "## Renamed repos (canonical)",
        "",
        "| # | Repo | Old | New |",
        "|---:|---|---|---|",
    ]
    for num, name, slug, old, new in hist:
        lines.append("| %s | %s | `%s` | `%s` |" % (num, name, old, new))
    if gone or dead:
        lines += ["", "## Upstream deleted", "", "| # | Repo | URL |", "|---:|---|---|"]
        for num in sorted(set(gone) | set(dead)):
            repo = dead.get(num) or (checks.get(num) or {}).get("repo", "")
            name = next((r[1] for r in rows if str(r[0]) == num), "")
            lines.append("| %s | %s | `https://github.com/%s` |" % (num, name, repo))
    lines += ["", "Ye entries adapter hi rehte hain (honest `available=False`); koi fake",
              "fallback nahi lagaya gaya.", ""]
    with open(audit_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))
    print("catalog + %s + registry + tracker + %s updated"
          % (os.path.basename(builder.WAVE_FILE), os.path.basename(audit_path)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
